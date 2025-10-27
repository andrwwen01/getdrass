package com.dualscreen.player;

import android.content.Context;
import android.database.Cursor;
import android.net.Uri;
import android.provider.MediaStore;
import java.io.File;

public class FileUtils {
    
    private static final String[] VIDEO_EXTENSIONS = {
        "mp4", "avi", "mkv", "mov", "3gp", "webm"
    };
    
    private static final String[] IMAGE_EXTENSIONS = {
        "jpg", "jpeg", "png", "gif", "bmp", "webp"
    };
    
    public static String getPath(Context context, Uri uri) {
        if (uri == null) {
            return null;
        }
        
        if ("content".equalsIgnoreCase(uri.getScheme())) {
            String[] projection = { MediaStore.Images.Media.DATA };
            Cursor cursor = null;
            try {
                cursor = context.getContentResolver().query(uri, projection, null, null, null);
                if (cursor != null && cursor.moveToFirst()) {
                    int columnIndex = cursor.getColumnIndexOrThrow(MediaStore.Images.Media.DATA);
                    return cursor.getString(columnIndex);
                }
            } catch (Exception e) {
                e.printStackTrace();
            } finally {
                if (cursor != null) {
                    cursor.close();
                }
            }
        } else if ("file".equalsIgnoreCase(uri.getScheme())) {
            return uri.getPath();
        }
        
        return null;
    }
    
    public static String getFileName(String filePath) {
        if (filePath == null) {
            return "";
        }
        File file = new File(filePath);
        return file.getName();
    }
    
    public static String getFileExtension(String filePath) {
        if (filePath == null) {
            return "";
        }
        int lastDotIndex = filePath.lastIndexOf('.');
        if (lastDotIndex > 0 && lastDotIndex < filePath.length() - 1) {
            return filePath.substring(lastDotIndex + 1).toLowerCase();
        }
        return "";
    }
    
    public static boolean isVideo(String filePath) {
        String extension = getFileExtension(filePath);
        for (String videoExt : VIDEO_EXTENSIONS) {
            if (videoExt.equals(extension)) {
                return true;
            }
        }
        return false;
    }
    
    public static boolean isImage(String filePath) {
        String extension = getFileExtension(filePath);
        for (String imageExt : IMAGE_EXTENSIONS) {
            if (imageExt.equals(extension)) {
                return true;
            }
        }
        return false;
    }
}
