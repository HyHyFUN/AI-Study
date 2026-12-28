package com.example.taskapi.controller;

import com.example.taskapi.exception.TaskNotFoundException;
import com.example.taskapi.model.Task;
import com.example.taskapi.service.TaskService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.mockito.BDDMockito.given;
import static org.mockito.BDDMockito.willDoNothing;
import static org.mockito.BDDMockito.willThrow;
import static org.mockito.Mockito.verify;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(TaskController.class)
class TaskControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private TaskService taskService;

    @Test
    void create_validRequest_returns201() throws Exception {
        given(taskService.create("Learn Claude")).willReturn(new Task(1L, "Learn Claude", false));

        mockMvc.perform(post("/api/tasks").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\"Learn Claude\"}"))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").value(1))
                .andExpect(jsonPath("$.done").value(false));
    }

    @Test
    void create_blankTitle_returns400() throws Exception {
        mockMvc.perform(post("/api/tasks").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"title\":\" \"}"))
                .andExpect(status().isBadRequest());
    }

    @Test
    void getById_existingTask_returns200() throws Exception {
        given(taskService.getById(1L)).willReturn(new Task(1L, "Learn Claude", false));

        mockMvc.perform(get("/api/tasks/1"))
                .andExpect(status().isOk())
                .andExpect(content().json("{\"id\":1,\"title\":\"Learn Claude\",\"done\":false}", true));
    }

    @Test
    void getById_unknownId_returns404() throws Exception {
        given(taskService.getById(99L)).willThrow(new TaskNotFoundException(99L));

        mockMvc.perform(get("/api/tasks/99")).andExpect(status().isNotFound());
    }

    @Test
    void complete_existingTask_returns200() throws Exception {
        given(taskService.complete(1L)).willReturn(new Task(1L, "Learn Claude", true));

        mockMvc.perform(put("/api/tasks/1/complete"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(1))
                .andExpect(jsonPath("$.title").value("Learn Claude"))
                .andExpect(jsonPath("$.done").value(true));
    }

    @Test
    void complete_unknownId_returns404() throws Exception {
        given(taskService.complete(99L)).willThrow(new TaskNotFoundException(99L));

        mockMvc.perform(put("/api/tasks/99/complete")).andExpect(status().isNotFound());
    }

    @Test
    void delete_existingTask_returns204() throws Exception {
        mockMvc.perform(delete("/api/tasks/1"))
                .andExpect(status().isNoContent())
                .andExpect(content().string(""));

        verify(taskService).delete(1L);
    }

    @Test
    void delete_unknownId_returns404() throws Exception {
        willThrow(new TaskNotFoundException(99L)).given(taskService).delete(99L);

        mockMvc.perform(delete("/api/tasks/99")).andExpect(status().isNotFound());
    }

    @Test
    void delete_sameTaskTwice_returns204Then404() throws Exception {
        willDoNothing().willThrow(new TaskNotFoundException(1L)).given(taskService).delete(1L);

        mockMvc.perform(delete("/api/tasks/1")).andExpect(status().isNoContent());
        mockMvc.perform(delete("/api/tasks/1")).andExpect(status().isNotFound());
    }

    @Test
    void count_existingTasks_returns200() throws Exception {
        given(taskService.count()).willReturn(3);

        mockMvc.perform(get("/api/tasks/count"))
                .andExpect(status().isOk())
                .andExpect(content().json("{\"count\":3}", true));
    }

    @Test
    void count_unsupportedMethod_returns405() throws Exception {
        mockMvc.perform(post("/api/tasks/count")).andExpect(status().isMethodNotAllowed());
    }
}
