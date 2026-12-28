package com.example.taskapi.service;

import com.example.taskapi.exception.TaskNotFoundException;
import com.example.taskapi.model.Task;
import com.example.taskapi.repository.TaskRepository;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class TaskServiceTest {

    private final TaskService taskService = new TaskService(new TaskRepository());

    @Test
    void create_validTitle_savesTrimmedAndNotDone() {
        Task created = taskService.create("  Learn Claude  ");

        Task found = taskService.getById(created.getId());
        assertThat(found.getTitle()).isEqualTo("Learn Claude");
        assertThat(found.isDone()).isFalse();
    }

    @Test
    void getById_unknownId_throwsNotFound() {
        assertThatThrownBy(() -> taskService.getById(99L)).isInstanceOf(TaskNotFoundException.class);
    }

    @Test
    void complete_existingTask_marksDoneAndSaves() {
        Task created = taskService.create("Learn Claude");

        Task completed = taskService.complete(created.getId());

        assertThat(completed.getId()).isEqualTo(created.getId());
        assertThat(completed.getTitle()).isEqualTo("Learn Claude");
        assertThat(completed.isDone()).isTrue();
        assertThat(taskService.getById(created.getId()).isDone()).isTrue();
    }

    @Test
    void complete_alreadyDone_staysDone() {
        Task created = taskService.create("Learn Claude");
        taskService.complete(created.getId());

        Task completedAgain = taskService.complete(created.getId());

        assertThat(completedAgain.isDone()).isTrue();
        assertThat(taskService.getAll()).hasSize(1);
    }

    @Test
    void complete_unknownId_throwsNotFound() {
        assertThatThrownBy(() -> taskService.complete(99L)).isInstanceOf(TaskNotFoundException.class);
        assertThat(taskService.getAll()).isEmpty();
    }

    @Test
    void delete_existingTask_removesOnlyThatTask() {
        Task deleted = taskService.create("Learn Claude");
        Task kept = taskService.create("Learn Spring");

        taskService.delete(deleted.getId());

        assertThatThrownBy(() -> taskService.getById(deleted.getId())).isInstanceOf(TaskNotFoundException.class);
        assertThat(taskService.getAll()).extracting(Task::getId).containsExactly(kept.getId());
    }

    @Test
    void delete_unknownId_throwsNotFound() {
        taskService.create("Learn Claude");

        assertThatThrownBy(() -> taskService.delete(99L)).isInstanceOf(TaskNotFoundException.class);
        assertThat(taskService.getAll()).hasSize(1);
    }

    @Test
    void delete_alreadyDeleted_throwsNotFound() {
        Task created = taskService.create("Learn Claude");
        taskService.delete(created.getId());

        assertThatThrownBy(() -> taskService.delete(created.getId())).isInstanceOf(TaskNotFoundException.class);
    }

    @Test
    void count_noTasks_returnsZero() {
        assertThat(taskService.count()).isZero();
    }

    @Test
    void count_afterCreateCompleteAndDelete_countsRemainingTasks() {
        Task completed = taskService.create("Learn Claude");
        Task deleted = taskService.create("Learn Spring");
        taskService.create("Learn Java");
        taskService.complete(completed.getId());
        taskService.delete(deleted.getId());

        assertThat(taskService.count()).isEqualTo(2);
    }

    @Test
    void count_afterFailedDelete_staysUnchanged() {
        taskService.create("Learn Claude");

        assertThatThrownBy(() -> taskService.delete(99L)).isInstanceOf(TaskNotFoundException.class);
        assertThat(taskService.count()).isEqualTo(1);
    }
}
