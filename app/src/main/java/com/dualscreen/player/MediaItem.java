package com.dualscreen.player;

import java.io.Serializable;

public class MediaItem implements Serializable {
    private String filePath;
    private String fileName;
    private MediaType type;
    private long duration;

    public enum MediaType {
        VIDEO, IMAGE
    }

    public MediaItem(String filePath, String fileName, MediaType type) {
        this.filePath = filePath;
        this.fileName = fileName;
        this.type = type;
        this.duration = 0;
    }

    public String getFilePath() {
        return filePath;
    }

    public void setFilePath(String filePath) {
        this.filePath = filePath;
    }

    public String getFileName() {
        return fileName;
    }

    public void setFileName(String fileName) {
        this.fileName = fileName;
    }

    public MediaType getType() {
        return type;
    }

    public void setType(MediaType type) {
        this.type = type;
    }

    public long getDuration() {
        return duration;
    }

    public void setDuration(long duration) {
        this.duration = duration;
    }

    public boolean isVideo() {
        return type == MediaType.VIDEO;
    }

    public boolean isImage() {
        return type == MediaType.IMAGE;
    }
}
