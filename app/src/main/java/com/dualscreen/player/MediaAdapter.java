package com.dualscreen.player;

import android.content.Context;
import android.support.v7.widget.RecyclerView;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.TextView;
import com.bumptech.glide.Glide;
import java.util.Collections;
import java.util.List;

public class MediaAdapter extends RecyclerView.Adapter<MediaAdapter.ViewHolder> {
    
    private List<MediaItem> items;
    private Context context;
    private OnItemClickListener listener;
    
    public interface OnItemClickListener {
        void onItemClick(int position);
        void onDeleteClick(int position);
    }
    
    public MediaAdapter(Context context, List<MediaItem> items) {
        this.context = context;
        this.items = items;
    }
    
    public void setOnItemClickListener(OnItemClickListener listener) {
        this.listener = listener;
    }
    
    @Override
    public ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(context).inflate(R.layout.item_media, parent, false);
        return new ViewHolder(view);
    }
    
    @Override
    public void onBindViewHolder(ViewHolder holder, int position) {
        MediaItem item = items.get(position);
        
        holder.fileName.setText(item.getFileName());
        holder.filePath.setText(item.getFilePath());
        holder.mediaType.setText(item.isVideo() ? 
            context.getString(R.string.video) : context.getString(R.string.image));
        
        Glide.with(context)
            .load(item.getFilePath())
            .into(holder.thumbnail);
        
        holder.btnDelete.setOnClickListener(v -> {
            if (listener != null) {
                listener.onDeleteClick(holder.getAdapterPosition());
            }
        });
        
        holder.itemView.setOnClickListener(v -> {
            if (listener != null) {
                listener.onItemClick(holder.getAdapterPosition());
            }
        });
    }
    
    @Override
    public int getItemCount() {
        return items.size();
    }
    
    public void moveItem(int fromPosition, int toPosition) {
        if (fromPosition < toPosition) {
            for (int i = fromPosition; i < toPosition; i++) {
                Collections.swap(items, i, i + 1);
            }
        } else {
            for (int i = fromPosition; i > toPosition; i--) {
                Collections.swap(items, i, i - 1);
            }
        }
        notifyItemMoved(fromPosition, toPosition);
    }
    
    public static class ViewHolder extends RecyclerView.ViewHolder {
        ImageView thumbnail;
        TextView fileName;
        TextView mediaType;
        TextView filePath;
        ImageButton btnDelete;
        
        public ViewHolder(View itemView) {
            super(itemView);
            thumbnail = itemView.findViewById(R.id.thumbnail);
            fileName = itemView.findViewById(R.id.fileName);
            mediaType = itemView.findViewById(R.id.mediaType);
            filePath = itemView.findViewById(R.id.filePath);
            btnDelete = itemView.findViewById(R.id.btnDelete);
        }
    }
}
