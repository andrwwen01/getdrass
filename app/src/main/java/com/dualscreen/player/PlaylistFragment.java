package com.dualscreen.player;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.support.v4.app.Fragment;
import android.support.v7.widget.LinearLayoutManager;
import android.support.v7.widget.RecyclerView;
import android.support.v7.widget.helper.ItemTouchHelper;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.TextView;
import java.util.List;

public class PlaylistFragment extends Fragment {
    
    private static final String ARG_SCREEN_TYPE = "screen_type";
    private static final int REQUEST_CODE_SELECT_MEDIA = 100;
    
    public enum ScreenType {
        MAIN, SECONDARY
    }
    
    private ScreenType screenType;
    private RecyclerView recyclerView;
    private TextView emptyView;
    private MediaAdapter adapter;
    private PlaylistManager playlistManager;
    private OnPlaylistChangeListener listener;
    
    public interface OnPlaylistChangeListener {
        void onPlaylistChanged(ScreenType screenType);
    }
    
    public static PlaylistFragment newInstance(ScreenType screenType) {
        PlaylistFragment fragment = new PlaylistFragment();
        Bundle args = new Bundle();
        args.putSerializable(ARG_SCREEN_TYPE, screenType);
        fragment.setArguments(args);
        return fragment;
    }
    
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (getArguments() != null) {
            screenType = (ScreenType) getArguments().getSerializable(ARG_SCREEN_TYPE);
        }
        playlistManager = PlaylistManager.getInstance(getContext());
    }
    
    @Override
    public View onCreateView(LayoutInflater inflater, ViewGroup container, Bundle savedInstanceState) {
        View view = inflater.inflate(R.layout.fragment_playlist, container, false);
        
        recyclerView = view.findViewById(R.id.recyclerView);
        emptyView = view.findViewById(R.id.emptyView);
        Button btnAddMedia = view.findViewById(R.id.btnAddMedia);
        
        setupRecyclerView();
        
        btnAddMedia.setOnClickListener(v -> openMediaPicker());
        
        updateUI();
        
        return view;
    }
    
    private void setupRecyclerView() {
        recyclerView.setLayoutManager(new LinearLayoutManager(getContext()));
        
        List<MediaItem> playlist = screenType == ScreenType.MAIN ?
            playlistManager.getMainPlaylist() : playlistManager.getSecondaryPlaylist();
        
        adapter = new MediaAdapter(getContext(), playlist);
        adapter.setOnItemClickListener(new MediaAdapter.OnItemClickListener() {
            @Override
            public void onItemClick(int position) {
                if (listener != null) {
                    listener.onPlaylistChanged(screenType);
                }
            }
            
            @Override
            public void onDeleteClick(int position) {
                if (screenType == ScreenType.MAIN) {
                    playlistManager.removeFromMainPlaylist(position);
                } else {
                    playlistManager.removeFromSecondaryPlaylist(position);
                }
                adapter.notifyItemRemoved(position);
                updateUI();
                if (listener != null) {
                    listener.onPlaylistChanged(screenType);
                }
            }
        });
        
        recyclerView.setAdapter(adapter);
        
        ItemTouchHelper itemTouchHelper = new ItemTouchHelper(new ItemTouchHelper.SimpleCallback(
            ItemTouchHelper.UP | ItemTouchHelper.DOWN, 0) {
            
            @Override
            public boolean onMove(RecyclerView recyclerView, RecyclerView.ViewHolder viewHolder, 
                                RecyclerView.ViewHolder target) {
                int fromPosition = viewHolder.getAdapterPosition();
                int toPosition = target.getAdapterPosition();
                
                adapter.moveItem(fromPosition, toPosition);
                
                if (screenType == ScreenType.MAIN) {
                    playlistManager.moveMainPlaylistItem(fromPosition, toPosition);
                } else {
                    playlistManager.moveSecondaryPlaylistItem(fromPosition, toPosition);
                }
                
                return true;
            }
            
            @Override
            public void onSwiped(RecyclerView.ViewHolder viewHolder, int direction) {
            }
        });
        
        itemTouchHelper.attachToRecyclerView(recyclerView);
    }
    
    private void openMediaPicker() {
        Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
        intent.setType("*/*");
        intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[] {
            "video/mp4", "video/avi", "video/x-matroska", "video/quicktime", 
            "video/3gpp", "video/webm",
            "image/jpeg", "image/png", "image/gif", "image/bmp", "image/webp"
        });
        startActivityForResult(intent, REQUEST_CODE_SELECT_MEDIA);
    }
    
    @Override
    public void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        
        if (requestCode == REQUEST_CODE_SELECT_MEDIA && resultCode == Activity.RESULT_OK && data != null) {
            String filePath = FileUtils.getPath(getContext(), data.getData());
            if (filePath != null) {
                String fileName = FileUtils.getFileName(filePath);
                MediaItem.MediaType type = FileUtils.isVideo(filePath) ? 
                    MediaItem.MediaType.VIDEO : MediaItem.MediaType.IMAGE;
                
                MediaItem item = new MediaItem(filePath, fileName, type);
                
                if (screenType == ScreenType.MAIN) {
                    playlistManager.addToMainPlaylist(item);
                } else {
                    playlistManager.addToSecondaryPlaylist(item);
                }
                
                adapter.notifyItemInserted(adapter.getItemCount() - 1);
                updateUI();
                
                if (listener != null) {
                    listener.onPlaylistChanged(screenType);
                }
            }
        }
    }
    
    private void updateUI() {
        int itemCount = adapter.getItemCount();
        recyclerView.setVisibility(itemCount > 0 ? View.VISIBLE : View.GONE);
        emptyView.setVisibility(itemCount > 0 ? View.GONE : View.VISIBLE);
    }
    
    public void setOnPlaylistChangeListener(OnPlaylistChangeListener listener) {
        this.listener = listener;
    }
    
    public void refresh() {
        if (adapter != null) {
            adapter.notifyDataSetChanged();
            updateUI();
        }
    }
}
