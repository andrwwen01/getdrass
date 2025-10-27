package com.dualscreen.player;

import android.content.Context;
import android.content.SharedPreferences;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.lang.reflect.Type;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class PlaylistManager {
    private static final String PREF_NAME = "DualScreenPlayer";
    private static final String KEY_MAIN_PLAYLIST = "main_playlist";
    private static final String KEY_SECONDARY_PLAYLIST = "secondary_playlist";
    private static final String KEY_IMAGE_DURATION = "image_duration";
    private static final String KEY_LOOP_MODE = "loop_mode";
    
    private static PlaylistManager instance;
    private SharedPreferences prefs;
    private Gson gson;
    
    private List<MediaItem> mainPlaylist;
    private List<MediaItem> secondaryPlaylist;
    
    private PlaylistManager(Context context) {
        prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
        gson = new Gson();
        loadPlaylists();
    }
    
    public static synchronized PlaylistManager getInstance(Context context) {
        if (instance == null) {
            instance = new PlaylistManager(context.getApplicationContext());
        }
        return instance;
    }
    
    private void loadPlaylists() {
        Type type = new TypeToken<List<MediaItem>>() {}.getType();
        
        String mainJson = prefs.getString(KEY_MAIN_PLAYLIST, null);
        mainPlaylist = mainJson != null ? gson.fromJson(mainJson, type) : new ArrayList<MediaItem>();
        
        String secondaryJson = prefs.getString(KEY_SECONDARY_PLAYLIST, null);
        secondaryPlaylist = secondaryJson != null ? gson.fromJson(secondaryJson, type) : new ArrayList<MediaItem>();
    }
    
    public void savePlaylists() {
        String mainJson = gson.toJson(mainPlaylist);
        String secondaryJson = gson.toJson(secondaryPlaylist);
        
        prefs.edit()
            .putString(KEY_MAIN_PLAYLIST, mainJson)
            .putString(KEY_SECONDARY_PLAYLIST, secondaryJson)
            .apply();
    }
    
    public List<MediaItem> getMainPlaylist() {
        return mainPlaylist;
    }
    
    public List<MediaItem> getSecondaryPlaylist() {
        return secondaryPlaylist;
    }
    
    public void addToMainPlaylist(MediaItem item) {
        mainPlaylist.add(item);
        savePlaylists();
    }
    
    public void addToSecondaryPlaylist(MediaItem item) {
        secondaryPlaylist.add(item);
        savePlaylists();
    }
    
    public void removeFromMainPlaylist(int position) {
        if (position >= 0 && position < mainPlaylist.size()) {
            mainPlaylist.remove(position);
            savePlaylists();
        }
    }
    
    public void removeFromSecondaryPlaylist(int position) {
        if (position >= 0 && position < secondaryPlaylist.size()) {
            secondaryPlaylist.remove(position);
            savePlaylists();
        }
    }
    
    public void moveMainPlaylistItem(int fromPosition, int toPosition) {
        if (fromPosition >= 0 && fromPosition < mainPlaylist.size() &&
            toPosition >= 0 && toPosition < mainPlaylist.size()) {
            MediaItem item = mainPlaylist.remove(fromPosition);
            mainPlaylist.add(toPosition, item);
            savePlaylists();
        }
    }
    
    public void moveSecondaryPlaylistItem(int fromPosition, int toPosition) {
        if (fromPosition >= 0 && fromPosition < secondaryPlaylist.size() &&
            toPosition >= 0 && toPosition < secondaryPlaylist.size()) {
            MediaItem item = secondaryPlaylist.remove(fromPosition);
            secondaryPlaylist.add(toPosition, item);
            savePlaylists();
        }
    }
    
    public int getImageDuration() {
        return prefs.getInt(KEY_IMAGE_DURATION, 5);
    }
    
    public void setImageDuration(int seconds) {
        prefs.edit().putInt(KEY_IMAGE_DURATION, seconds).apply();
    }
    
    public boolean isLoopMode() {
        return prefs.getBoolean(KEY_LOOP_MODE, true);
    }
    
    public void setLoopMode(boolean enabled) {
        prefs.edit().putBoolean(KEY_LOOP_MODE, enabled).apply();
    }
}
