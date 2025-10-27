package com.dualscreen.player;

import android.os.Bundle;
import android.support.v7.app.AppCompatActivity;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.Toast;

public class SettingsActivity extends AppCompatActivity {
    
    private EditText imageDurationInput;
    private CheckBox loopModeCheckbox;
    private PlaylistManager playlistManager;
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_settings);
        
        if (getSupportActionBar() != null) {
            getSupportActionBar().setDisplayHomeAsUpEnabled(true);
        }
        
        playlistManager = PlaylistManager.getInstance(this);
        
        imageDurationInput = findViewById(R.id.imageDurationInput);
        loopModeCheckbox = findViewById(R.id.loopModeCheckbox);
        Button btnSave = findViewById(R.id.btnSave);
        
        loadSettings();
        
        btnSave.setOnClickListener(v -> saveSettings());
    }
    
    private void loadSettings() {
        imageDurationInput.setText(String.valueOf(playlistManager.getImageDuration()));
        loopModeCheckbox.setChecked(playlistManager.isLoopMode());
    }
    
    private void saveSettings() {
        try {
            int duration = Integer.parseInt(imageDurationInput.getText().toString());
            if (duration < 1) {
                Toast.makeText(this, "图片时长必须大于0", Toast.LENGTH_SHORT).show();
                return;
            }
            
            playlistManager.setImageDuration(duration);
            playlistManager.setLoopMode(loopModeCheckbox.isChecked());
            
            Toast.makeText(this, "设置已保存", Toast.LENGTH_SHORT).show();
            finish();
        } catch (NumberFormatException e) {
            Toast.makeText(this, "请输入有效的数字", Toast.LENGTH_SHORT).show();
        }
    }
    
    @Override
    public boolean onSupportNavigateUp() {
        finish();
        return true;
    }
}
