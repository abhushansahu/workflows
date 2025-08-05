# Workflow Orchestrator Framework

An extensible, object-oriented Python framework for authoring, scheduling, and visualizing data-driven workflows via Jupyter notebooks. Built atop LangGraph, it employs SOLID principles and abstract base classes, supports cron-style scheduling, and integrates Supabase vector store for AI-powered marketing workflows.

## Features

- **SOLID-Compliant Architecture**: Abstract base classes define tasks, pipelines, and schedulers
- **Jupyter Notebook Integration**: Define workflows directly in notebooks
- **Cron Scheduling**: Automatic workflow scheduling with system cron
- **LangGraph Integration**: Custom nodes and edges for complex workflows
- **Supabase Vector Store**: AI-powered embedding storage and retrieval
- **Extensible Design**: Easy to add new tasks and workflows

## Quick Start

```python
from framework import NotebookWorkflow, CronJobScheduler
from tasks import FetchSupabaseEmbeddings, AIQueryTask, EvaluatePerformance

class MarketingWorkflow(NotebookWorkflow):
    def define(self):
        self.add_task(FetchSupabaseEmbeddings(source="campaign_data"))
        self.add_task(AIQueryTask(model="gpt-4", prompt="{{ user_prompt }}"))
        self.add_task(EvaluatePerformance(metrics=["ctr", "conversion_rate"]))

# Instantiate and register
wf = MarketingWorkflow(config_path="marketing.yaml")
wf.validate()
CronJobScheduler.register(wf, cron="0 2 * * *")  # daily at 2am
```

## Installation

```bash
pip install workflow-orchestrator
```

## Development Setup

```bash
git clone https://github.com/yourusername/workflow-orchestrator.git
cd workflow-orchestrator
pip install -e ".[dev]"
pytest
```

## Architecture

### Core Components

- **Workflow Engine**: Abstract base classes and concrete implementations
- **Scheduler**: CronJobScheduler for system-level scheduling
- **LangGraph Extensions**: Custom nodes for marketing workflows
- **Data Layer**: SupabaseVectorStore adapter
- **UI Dashboard**: React-based visualization (future)

### SOLID Principles

- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Subtypes are substitutable for base types
- **Interface Segregation**: Clients depend only on interfaces they use
- **Dependency Inversion**: High-level modules depend on abstractions

## Configuration

Workflows are defined using YAML configuration files:

```yaml
workflow:
  name: marketing_analysis
  schedule: "0 2 * * *"
  parameters:
    user_prompt: "Analyze last week's campaign performance"
    supabase:
      url: ${SUPABASE_URL}
      key: ${SUPABASE_KEY}
tasks:
  - type: FetchSupabaseEmbeddings
    params:
      table: campaign_data
  - type: AIQueryTask
    params:
      model: gpt-4
      prompt: "{{ user_prompt }}"
  - type: EvaluatePerformance
    params:
      metrics:
        - ctr
        - conversion_rate
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details. 