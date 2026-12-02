# TaskFlow UML Class Diagram

```mermaid
classDiagram
    class Task {
        +int id
        +str title
        +str description
        +Priority priority
        +TaskStatus status
        +TaskType task_type
        +int recurrence_days
        +str due_date
        +int category_id
        +list~str~ tags
        +mark_completed()
        +reopen()
    }

    class Category {
        +int id
        +str name
        +str color
        +str created_at
    }

    class Notification {
        +int id
        +int task_id
        +str event_type
        +str message
        +str channel
        +bool is_read
    }

    class TaskRepository {
        <<interface>>
        +create(task) Task
        +get_by_id(id) Task
        +list_all() list~Task~
        +update(task) Task
        +delete(id) bool
    }

    class SQLiteTaskRepository {
        -DatabaseManager db
        +create(task) Task
        +get_by_id(id) Task
        +list_all() list~Task~
        +update(task) Task
        +delete(id) bool
    }

    class TaskFactory {
        <<abstract>>
        +create(...) Task
    }
    class StandardTaskFactory
    class UrgentTaskFactory
    class RecurringTaskFactory
    class TaskFactoryRegistry {
        +create_task(task_type, ...) Task
    }

    class TaskService {
        -TaskRepository repository
        -TaskEventBus event_bus
        +create_task(...) Task
        +complete_task(id) Task
        +reopen_task(id) Task
        +schedule_next_occurrence(task) Task
        +get_status_counts() dict
    }

    class TaskFilterStrategy {
        <<interface>>
        +filter(tasks) list~Task~
    }
    class StatusFilterStrategy
    class PriorityFilterStrategy
    class CategoryFilterStrategy
    class SearchFilterStrategy
    class OverdueFilterStrategy
    class CompositeFilterStrategy

    class TaskSortStrategy {
        <<interface>>
        +sort(tasks) list~Task~
    }
    class PrioritySortStrategy
    class DueDateSortStrategy

    class TaskQueryService {
        +query(tasks, ...) list~Task~
    }

    class TaskObserver {
        <<interface>>
        +on_event(event)
    }
    class InAppNotificationObserver
    class WebhookNotificationObserver {
        -NotificationTransport transport
    }
    class TaskEventBus {
        -list~TaskObserver~ observers
        +subscribe(observer)
        +publish(event)
    }

    class TaskExporter {
        <<interface>>
        +export(tasks) str
    }
    class JSONTaskExporter
    class CSVTaskExporter
    class ExporterDecorator {
        #TaskExporter wrapped
        +export(tasks) str
    }
    class TimestampedExportDecorator
    class SummaryHeaderExportDecorator

    TaskRepository <|.. SQLiteTaskRepository
    TaskService --> TaskRepository
    TaskService --> TaskFactoryRegistry
    TaskService --> TaskEventBus
    TaskFactory <|-- StandardTaskFactory
    TaskFactory <|-- UrgentTaskFactory
    TaskFactory <|-- RecurringTaskFactory
    TaskFactoryRegistry --> TaskFactory

    TaskFilterStrategy <|.. StatusFilterStrategy
    TaskFilterStrategy <|.. PriorityFilterStrategy
    TaskFilterStrategy <|.. CategoryFilterStrategy
    TaskFilterStrategy <|.. SearchFilterStrategy
    TaskFilterStrategy <|.. OverdueFilterStrategy
    TaskFilterStrategy <|.. CompositeFilterStrategy
    TaskSortStrategy <|.. PrioritySortStrategy
    TaskSortStrategy <|.. DueDateSortStrategy
    TaskQueryService --> TaskFilterStrategy
    TaskQueryService --> TaskSortStrategy

    TaskObserver <|.. InAppNotificationObserver
    TaskObserver <|.. WebhookNotificationObserver
    TaskEventBus o-- TaskObserver

    TaskExporter <|.. JSONTaskExporter
    TaskExporter <|.. CSVTaskExporter
    TaskExporter <|.. ExporterDecorator
    ExporterDecorator o-- TaskExporter
    ExporterDecorator <|-- TimestampedExportDecorator
    ExporterDecorator <|-- SummaryHeaderExportDecorator
```
