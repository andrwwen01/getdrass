package com.dualscreen.player;

import android.app.Presentation;
import android.content.Context;
import android.os.Bundle;
import android.view.Display;
import android.view.WindowManager;
import android.widget.ImageView;
import com.google.android.exoplayer2.ui.PlayerView;

public class SecondaryDisplayPresentation extends Presentation {
    
    private PlayerView playerView;
    private ImageView imageView;
    private MediaPlayerController mediaController;
    
    public SecondaryDisplayPresentation(Context context, Display display) {
        super(context, display);
    }
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.presentation_secondary);
        
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        
        playerView = findViewById(R.id.secondaryPlayerView);
        imageView = findViewById(R.id.secondaryImageView);
        
        mediaController = new MediaPlayerController(getContext(), playerView, imageView);
    }
    
    public MediaPlayerController getMediaController() {
        return mediaController;
    }
    
    public void startPlayback() {
        if (mediaController != null) {
            PlaylistManager playlistManager = PlaylistManager.getInstance(getContext());
            mediaController.setPlaylist(playlistManager.getSecondaryPlaylist());
            mediaController.play();
        }
    }
    
    public void stopPlayback() {
        if (mediaController != null) {
            mediaController.stop();
        }
    }
    
    @Override
    protected void onStop() {
        super.onStop();
        if (mediaController != null) {
            mediaController.release();
        }
    }
}
