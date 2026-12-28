package com.example.taskapi.dto;

import com.example.taskapi.model.Task;

public class TaskResponse {

    private final Long id;
    private final String title;
    private final boolean done;

    private TaskResponse(Long id, String title, boolean done) {
        this.id = id;
        this.title = title;
        this.done = done;
    }

    public static TaskResponse from(Task task) {
        return new TaskResponse(task.getId(), task.getTitle(), task.isDone());
    }

    public Long getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public boolean isDone() {
        return done;
    }
}
