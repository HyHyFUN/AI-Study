package com.example.taskapi.repository;

import com.example.taskapi.model.Task;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ConcurrentNavigableMap;
import java.util.concurrent.ConcurrentSkipListMap;
import java.util.concurrent.atomic.AtomicLong;

/** In-memory store: data is lost when the application restarts. */
@Repository
public class TaskRepository {

    private final ConcurrentNavigableMap<Long, Task> tasks = new ConcurrentSkipListMap<>();
    private final AtomicLong sequence = new AtomicLong();

    public Task create(String title) {
        Task task = new Task(sequence.incrementAndGet(), title, false);
        tasks.put(task.getId(), task);
        return task;
    }

    public Optional<Task> findById(Long id) {
        return Optional.ofNullable(tasks.get(id));
    }

    public List<Task> findAll() {
        return new ArrayList<>(tasks.values());
    }

    public int count() {
        return tasks.size();
    }

    public Optional<Task> markDone(Long id) {
        return Optional.ofNullable(tasks.computeIfPresent(id,
                (key, task) -> new Task(task.getId(), task.getTitle(), true)));
    }

    public boolean deleteById(Long id) {
        return tasks.remove(id) != null;
    }
}
