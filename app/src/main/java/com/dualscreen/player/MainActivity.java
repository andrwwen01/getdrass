package com.dualscreen.player;

import android.Manifest;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.hardware.display.DisplayManager;
import android.os.Bundle;
import android.support.annotation.NonNull;
import android.support.design.widget.TabLayout;
import android.support.v4.app.ActivityCompat;
import android.support.v4.content.ContextCompat;
import android.support.v4.view.ViewPager;
import android.support.v7.app.AppCompatActivity;
import android.support.v7.widget.Toolbar;
import android.view.Display;
import android.view.Menu;
import android.view.MenuItem;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.TextView;
import com.google.android.exoplayer2.ui.PlayerView;

public class MainActivity extends AppCompatActivity {
    
    private static final int REQUEST_PERMISSION_CODE = 100;
    
    private PlayerView mainPlayerView;
    private ImageView mainImageView;
    private TextView secondaryDisplayStatus;
    private Button btnPlayPause;
    private Button btnNext;
    private Button btnPrevious;
    
    private DisplayManager displayManager;
    private SecondaryDisplayPresentation presentation;
    private MediaPlayerController mainMediaController;
    private PlaylistManager playlistManager;
    private PlaylistPagerAdapter pagerAdapter;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        
        Toolbar toolbar = findViewById(R.id.toolbar);
        setSupportActionBar(toolbar);
        
        playlistManager = PlaylistManager.getInstance(this);
        
        initViews();
        setupViewPager();
        checkPermissions();
        setupDisplayManager();
        setupMediaController();
    }
    
    private void initViews() {
        mainPlayerView = findViewById(R.id.mainPlayerView);
        mainImageView = findViewById(R.id.mainImageView);
        secondaryDisplayStatus = findViewById(R.id.secondaryDisplayStatus);
        btnPlayPause = findViewById(R.id.btnPlayPause);
        btnNext = findViewById(R.id.btnNext);
        btnPrevious = findViewById(R.id.btnPrevious);
        
        btnPlayPause.setOnClickListener(v -> togglePlayPause());
        btnNext.setOnClickListener(v -> playNext());
        btnPrevious.setOnClickListener(v -> playPrevious());
    }
    
    private void setupViewPager() {
        ViewPager viewPager = findViewById(R.id.viewPager);
        TabLayout tabLayout = findViewById(R.id.tabLayout);
        
        pagerAdapter = new PlaylistPagerAdapter(getSupportFragmentManager(), this);
        viewPager.setAdapter(pagerAdapter);
        tabLayout.setupWithViewPager(viewPager);
        
        pagerAdapter.getMainFragment().setOnPlaylistChangeListener(screenType -> {
            if (screenType == PlaylistFragment.ScreenType.MAIN) {
                mainMediaController.setPlaylist(playlistManager.getMainPlaylist());
            }
        });
        
        pagerAdapter.getSecondaryFragment().setOnPlaylistChangeListener(screenType -> {
            if (screenType == PlaylistFragment.ScreenType.SECONDARY && presentation != null) {
                presentation.getMediaController().setPlaylist(playlistManager.getSecondaryPlaylist());
            }
        });
    }
    
    private void setupMediaController() {
        mainMediaController = new MediaPlayerController(this, mainPlayerView, mainImageView);
        mainMediaController.setPlaylist(playlistManager.getMainPlaylist());
        mainMediaController.setOnMediaChangeListener(new MediaPlayerController.OnMediaChangeListener() {
            @Override
            public void onMediaChanged(int index) {
            }
            
            @Override
            public void onPlaybackStateChanged(boolean isPlaying) {
                updatePlayPauseButton(isPlaying);
            }
        });
    }
    
    private void setupDisplayManager() {
        displayManager = (DisplayManager) getSystemService(Context.DISPLAY_SERVICE);
        displayManager.registerDisplayListener(displayListener, null);
        updateSecondaryDisplay();
    }
    
    private DisplayManager.DisplayListener displayListener = new DisplayManager.DisplayListener() {
        @Override
        public void onDisplayAdded(int displayId) {
            updateSecondaryDisplay();
        }
        
        @Override
        public void onDisplayRemoved(int displayId) {
            updateSecondaryDisplay();
        }
        
        @Override
        public void onDisplayChanged(int displayId) {
        }
    };
    
    private void updateSecondaryDisplay() {
        Display[] displays = displayManager.getDisplays();
        
        if (presentation != null) {
            presentation.dismiss();
            presentation = null;
        }
        
        if (displays.length > 1) {
            Display secondaryDisplay = displays[1];
            presentation = new SecondaryDisplayPresentation(this, secondaryDisplay);
            presentation.show();
            presentation.startPlayback();
            
            secondaryDisplayStatus.setText(R.string.secondary_display_connected);
        } else {
            secondaryDisplayStatus.setText(R.string.no_secondary_display);
        }
    }
    
    private void togglePlayPause() {
        if (mainMediaController.isPlaying()) {
            mainMediaController.pause();
            if (presentation != null) {
                presentation.getMediaController().pause();
            }
        } else {
            mainMediaController.play();
            if (presentation != null) {
                presentation.getMediaController().play();
            }
        }
    }
    
    private void playNext() {
        mainMediaController.playNext();
    }
    
    private void playPrevious() {
        mainMediaController.playPrevious();
    }
    
    private void updatePlayPauseButton(boolean isPlaying) {
        btnPlayPause.setText(isPlaying ? R.string.pause : R.string.play);
    }
    
    private void checkPermissions() {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.READ_EXTERNAL_STORAGE)
                != PackageManager.PERMISSION_GRANTED ||
            ContextCompat.checkSelfPermission(this, Manifest.permission.WRITE_EXTERNAL_STORAGE)
                != PackageManager.PERMISSION_GRANTED) {
            
            ActivityCompat.requestPermissions(this,
                new String[]{
                    Manifest.permission.READ_EXTERNAL_STORAGE,
                    Manifest.permission.WRITE_EXTERNAL_STORAGE
                },
                REQUEST_PERMISSION_CODE);
        }
    }
    
    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions,
                                          @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQUEST_PERMISSION_CODE) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
            }
        }
    }
    
    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        getMenuInflater().inflate(R.menu.menu_main, menu);
        return true;
    }
    
    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        int id = item.getItemId();
        if (id == R.id.action_settings) {
            startActivity(new Intent(this, SettingsActivity.class));
            return true;
        }
        return super.onOptionsItemSelected(item);
    }
    
    @Override
    protected void onResume() {
        super.onResume();
        if (mainMediaController != null && mainMediaController.isPlaying()) {
            mainMediaController.resume();
        }
    }
    
    @Override
    protected void onPause() {
        super.onPause();
        if (mainMediaController != null && mainMediaController.isPlaying()) {
            mainMediaController.pause();
        }
    }
    
    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (displayManager != null) {
            displayManager.unregisterDisplayListener(displayListener);
        }
        if (presentation != null) {
            presentation.dismiss();
        }
        if (mainMediaController != null) {
            mainMediaController.release();
        }
    }
}
