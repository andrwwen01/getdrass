package com.dualscreen.player;

import android.content.Context;
import android.net.Uri;
import android.os.Handler;
import android.view.View;
import android.widget.ImageView;
import com.bumptech.glide.Glide;
import com.google.android.exoplayer2.ExoPlayerFactory;
import com.google.android.exoplayer2.Player;
import com.google.android.exoplayer2.SimpleExoPlayer;
import com.google.android.exoplayer2.source.ExtractorMediaSource;
import com.google.android.exoplayer2.source.MediaSource;
import com.google.android.exoplayer2.ui.PlayerView;
import com.google.android.exoplayer2.upstream.DataSource;
import com.google.android.exoplayer2.upstream.DefaultDataSourceFactory;
import com.google.android.exoplayer2.util.Util;
import java.io.File;
import java.util.List;

public class MediaPlayerController {
    
    private Context context;
    private PlayerView playerView;
    private ImageView imageView;
    private SimpleExoPlayer exoPlayer;
    private Handler imageHandler;
    private Runnable imageRunnable;
    
    private List<MediaItem> playlist;
    private int currentIndex = 0;
    private boolean isPlaying = false;
    private PlaylistManager playlistManager;
    
    public interface OnMediaChangeListener {
        void onMediaChanged(int index);
        void onPlaybackStateChanged(boolean isPlaying);
    }
    
    private OnMediaChangeListener listener;
    
    public MediaPlayerController(Context context, PlayerView playerView, ImageView imageView) {
        this.context = context;
        this.playerView = playerView;
        this.imageView = imageView;
        this.playlistManager = PlaylistManager.getInstance(context);
        this.imageHandler = new Handler();
        
        initializePlayer();
    }
    
    private void initializePlayer() {
        exoPlayer = ExoPlayerFactory.newSimpleInstance(context);
        playerView.setPlayer(exoPlayer);
        
        exoPlayer.addListener(new Player.EventListener() {
            @Override
            public void onPlayerStateChanged(boolean playWhenReady, int playbackState) {
                if (playbackState == Player.STATE_ENDED) {
                    playNext();
                }
            }
        });
    }
    
    public void setPlaylist(List<MediaItem> playlist) {
        this.playlist = playlist;
        this.currentIndex = 0;
    }
    
    public void play() {
        if (playlist == null || playlist.isEmpty()) {
            return;
        }
        
        if (currentIndex >= playlist.size()) {
            if (playlistManager.isLoopMode()) {
                currentIndex = 0;
            } else {
                return;
            }
        }
        
        MediaItem item = playlist.get(currentIndex);
        
        if (item.isVideo()) {
            playVideo(item);
        } else {
            playImage(item);
        }
        
        isPlaying = true;
        
        if (listener != null) {
            listener.onMediaChanged(currentIndex);
            listener.onPlaybackStateChanged(true);
        }
    }
    
    private void playVideo(MediaItem item) {
        imageView.setVisibility(View.GONE);
        playerView.setVisibility(View.VISIBLE);
        
        cancelImageTimer();
        
        Uri uri = Uri.fromFile(new File(item.getFilePath()));
        DataSource.Factory dataSourceFactory = new DefaultDataSourceFactory(context,
            Util.getUserAgent(context, "DualScreenPlayer"));
        MediaSource mediaSource = new ExtractorMediaSource.Factory(dataSourceFactory)
            .createMediaSource(uri);
        
        exoPlayer.prepare(mediaSource);
        exoPlayer.setPlayWhenReady(true);
    }
    
    private void playImage(MediaItem item) {
        playerView.setVisibility(View.GONE);
        imageView.setVisibility(View.VISIBLE);
        
        exoPlayer.stop();
        
        Glide.with(context)
            .load(item.getFilePath())
            .into(imageView);
        
        cancelImageTimer();
        
        int duration = playlistManager.getImageDuration() * 1000;
        imageRunnable = new Runnable() {
            @Override
            public void run() {
                playNext();
            }
        };
        imageHandler.postDelayed(imageRunnable, duration);
    }
    
    private void cancelImageTimer() {
        if (imageRunnable != null) {
            imageHandler.removeCallbacks(imageRunnable);
            imageRunnable = null;
        }
    }
    
    public void pause() {
        if (playlist != null && !playlist.isEmpty() && currentIndex < playlist.size()) {
            MediaItem item = playlist.get(currentIndex);
            if (item.isVideo()) {
                exoPlayer.setPlayWhenReady(false);
            } else {
                cancelImageTimer();
            }
        }
        isPlaying = false;
        
        if (listener != null) {
            listener.onPlaybackStateChanged(false);
        }
    }
    
    public void resume() {
        if (playlist != null && !playlist.isEmpty() && currentIndex < playlist.size()) {
            MediaItem item = playlist.get(currentIndex);
            if (item.isVideo()) {
                exoPlayer.setPlayWhenReady(true);
            } else {
                int duration = playlistManager.getImageDuration() * 1000;
                imageRunnable = new Runnable() {
                    @Override
                    public void run() {
                        playNext();
                    }
                };
                imageHandler.postDelayed(imageRunnable, duration);
            }
        }
        isPlaying = true;
        
        if (listener != null) {
            listener.onPlaybackStateChanged(true);
        }
    }
    
    public void playNext() {
        if (playlist == null || playlist.isEmpty()) {
            return;
        }
        
        currentIndex++;
        
        if (currentIndex >= playlist.size()) {
            if (playlistManager.isLoopMode()) {
                currentIndex = 0;
            } else {
                pause();
                return;
            }
        }
        
        play();
    }
    
    public void playPrevious() {
        if (playlist == null || playlist.isEmpty()) {
            return;
        }
        
        currentIndex--;
        
        if (currentIndex < 0) {
            if (playlistManager.isLoopMode()) {
                currentIndex = playlist.size() - 1;
            } else {
                currentIndex = 0;
            }
        }
        
        play();
    }
    
    public void stop() {
        exoPlayer.stop();
        cancelImageTimer();
        isPlaying = false;
        
        if (listener != null) {
            listener.onPlaybackStateChanged(false);
        }
    }
    
    public void release() {
        if (exoPlayer != null) {
            exoPlayer.release();
            exoPlayer = null;
        }
        cancelImageTimer();
    }
    
    public boolean isPlaying() {
        return isPlaying;
    }
    
    public int getCurrentIndex() {
        return currentIndex;
    }
    
    public void setOnMediaChangeListener(OnMediaChangeListener listener) {
        this.listener = listener;
    }
}
