package com.example.taskapi.dto;

public class TaskCountResponse {

    private final int count;

    public TaskCountResponse(int count) {
        this.count = count;
    }

    public int getCount() {
        return count;
    }
}
