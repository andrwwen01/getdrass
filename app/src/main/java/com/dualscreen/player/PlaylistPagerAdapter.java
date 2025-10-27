package com.dualscreen.player;

import android.content.Context;
import android.support.v4.app.Fragment;
import android.support.v4.app.FragmentManager;
import android.support.v4.app.FragmentPagerAdapter;

public class PlaylistPagerAdapter extends FragmentPagerAdapter {
    
    private Context context;
    private PlaylistFragment mainFragment;
    private PlaylistFragment secondaryFragment;
    
    public PlaylistPagerAdapter(FragmentManager fm, Context context) {
        super(fm);
        this.context = context;
        mainFragment = PlaylistFragment.newInstance(PlaylistFragment.ScreenType.MAIN);
        secondaryFragment = PlaylistFragment.newInstance(PlaylistFragment.ScreenType.SECONDARY);
    }
    
    @Override
    public Fragment getItem(int position) {
        switch (position) {
            case 0:
                return mainFragment;
            case 1:
                return secondaryFragment;
            default:
                return mainFragment;
        }
    }
    
    @Override
    public int getCount() {
        return 2;
    }
    
    @Override
    public CharSequence getPageTitle(int position) {
        switch (position) {
            case 0:
                return context.getString(R.string.main_screen_playlist);
            case 1:
                return context.getString(R.string.secondary_screen_playlist);
            default:
                return "";
        }
    }
    
    public PlaylistFragment getMainFragment() {
        return mainFragment;
    }
    
    public PlaylistFragment getSecondaryFragment() {
        return secondaryFragment;
    }
}
