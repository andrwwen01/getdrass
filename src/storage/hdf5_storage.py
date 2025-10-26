import h5py
import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
from loguru import logger
import os


class HDF5Storage:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        storage_config = config.get("data_storage", {})
        
        self.base_dir = Path(storage_config.get("base_dir", "./data"))
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        hdf5_config = storage_config.get("hdf5", {})
        self.chunk_size = hdf5_config.get("chunk_size", 1000)
        self.compression = hdf5_config.get("compression", "gzip")
        self.compression_opts = hdf5_config.get("compression_opts", 4)
        
        self.current_file = None
        self.file_path = None
        
        logger.info(f"HDF5Storage initialized at {self.base_dir}")
    
    def create_dataset(
        self,
        dataset_name: str,
        overwrite: bool = False
    ) -> str:
        file_path = self.base_dir / f"{dataset_name}.h5"
        
        if file_path.exists() and not overwrite:
            logger.warning(f"Dataset {dataset_name} already exists")
            return str(file_path)
        
        self.file_path = file_path
        self.current_file = h5py.File(file_path, 'w')
        
        self.current_file.attrs['dataset_name'] = dataset_name
        self.current_file.attrs['version'] = '1.0'
        
        logger.info(f"Created HDF5 dataset: {file_path}")
        return str(file_path)
    
    def open_dataset(self, dataset_name: str, mode: str = 'r') -> bool:
        file_path = self.base_dir / f"{dataset_name}.h5"
        
        if not file_path.exists():
            logger.error(f"Dataset {dataset_name} not found")
            return False
        
        try:
            self.current_file = h5py.File(file_path, mode)
            self.file_path = file_path
            logger.info(f"Opened HDF5 dataset: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to open dataset: {e}")
            return False
    
    def save_episode(
        self,
        episode_id: int,
        observations: np.ndarray,
        actions: np.ndarray,
        rewards: np.ndarray,
        metadata: Optional[Dict[str, Any]] = None
    ):
        if self.current_file is None:
            logger.error("No dataset opened")
            return
        
        group_name = f"episode_{episode_id:06d}"
        
        if group_name in self.current_file:
            del self.current_file[group_name]
        
        episode_group = self.current_file.create_group(group_name)
        
        episode_group.create_dataset(
            'observations',
            data=observations,
            compression=self.compression,
            compression_opts=self.compression_opts,
            chunks=(min(self.chunk_size, len(observations)), *observations.shape[1:])
        )
        
        episode_group.create_dataset(
            'actions',
            data=actions,
            compression=self.compression,
            compression_opts=self.compression_opts,
            chunks=(min(self.chunk_size, len(actions)), *actions.shape[1:])
        )
        
        episode_group.create_dataset(
            'rewards',
            data=rewards,
            compression=self.compression,
            compression_opts=self.compression_opts
        )
        
        if metadata:
            for key, value in metadata.items():
                if isinstance(value, (str, int, float, bool)):
                    episode_group.attrs[key] = value
                elif isinstance(value, (list, tuple)):
                    episode_group.attrs[key] = str(value)
        
        self.current_file.flush()
        
        logger.debug(f"Saved episode {episode_id} to HDF5")
    
    def load_episode(self, episode_id: int) -> Optional[Dict[str, Any]]:
        if self.current_file is None:
            logger.error("No dataset opened")
            return None
        
        group_name = f"episode_{episode_id:06d}"
        
        if group_name not in self.current_file:
            logger.error(f"Episode {episode_id} not found")
            return None
        
        episode_group = self.current_file[group_name]
        
        data = {
            'observations': np.array(episode_group['observations']),
            'actions': np.array(episode_group['actions']),
            'rewards': np.array(episode_group['rewards']),
            'metadata': dict(episode_group.attrs)
        }
        
        return data
    
    def list_episodes(self) -> List[int]:
        if self.current_file is None:
            logger.error("No dataset opened")
            return []
        
        episode_ids = []
        for key in self.current_file.keys():
            if key.startswith('episode_'):
                episode_id = int(key.split('_')[1])
                episode_ids.append(episode_id)
        
        return sorted(episode_ids)
    
    def get_dataset_info(self) -> Dict[str, Any]:
        if self.current_file is None:
            return {}
        
        episode_ids = self.list_episodes()
        
        total_size = 0
        if self.file_path and self.file_path.exists():
            total_size = os.path.getsize(self.file_path)
        
        return {
            'dataset_name': self.current_file.attrs.get('dataset_name', 'unknown'),
            'version': self.current_file.attrs.get('version', 'unknown'),
            'num_episodes': len(episode_ids),
            'episode_ids': episode_ids,
            'file_size_mb': total_size / (1024 * 1024),
            'file_path': str(self.file_path)
        }
    
    def close(self):
        if self.current_file is not None:
            self.current_file.close()
            logger.info("HDF5 file closed")
            self.current_file = None
    
    def __del__(self):
        self.close()
