package com.example.taskapi.dto;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;

public class CreateTaskRequest {

    @NotBlank
    @Size(max = 100)
    private String title;

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }
}
