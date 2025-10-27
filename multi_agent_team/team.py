import csv
import os
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool  

CSV_FILE = "tasks.csv"

def read_tasks():
    if not os.path.exists(CSV_FILE):
        return []
    with open(CSV_FILE, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return [row["Task"] for row in reader]

def add_task(task_name):
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["Task"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({"Task": task_name})
    return f"Task '{task_name}' added!"

def show_tasks():
    tasks = read_tasks()
    if not tasks:
        return "No tasks found."
    return "\n".join([f"{i+1}. {t}" for i, t in enumerate(tasks)])

def analyze_tasks():
    tasks = read_tasks()
    if not tasks:
        return "No tasks to analyze."

    results = []
    for task in tasks:
        try:
            output = root_agent.run(task)
        except Exception:
            output = {"status": "Unknown", "risks": "Error", "suggestion": "Check manually"}

        
        status = output.get("status", "Unknown")
        risks = output.get("risks", "None")
        suggestion = output.get("suggestion", "None")

        results.append(f"{task}:\n  Status: {status}\n  Risks: {risks}\n  Suggestion: {suggestion}\n")

    return "\n".join(results)

add_task_tool = FunctionTool(add_task)
show_tasks_tool = FunctionTool(show_tasks)
analyze_tasks_tool = FunctionTool(analyze_tasks)

root_agent = LlmAgent(
    name="TaskAnalysisAgent",
    model="gemini-2.0-flash",
    instruction=(
        "Given a task description, return a plain-text analysis with:\n"
        "- Status: completion percentage or short status\n"
        "- Risks: possible blockers\n"
        "- Suggestion: next step or improvement\n"
    )
)

task_manager_agent = LlmAgent(
    name="TaskManagerAgent",
    model="gemini-2.0-flash",
    description="Manages tasks via tools",
    instruction="Understand user commands and call the correct tool",
    tools=[add_task_tool, show_tasks_tool, analyze_tasks_tool]
)

def task_manager_run(user_msg):
    msg = user_msg.strip().lower()
    if msg.startswith("add task"):
        task_name = user_msg[len("add task"):].strip()
        return add_task(task_name)
    elif msg.startswith("show tasks"):
        return show_tasks()
    elif msg.startswith("analyze tasks"):
        return analyze_tasks()
    else:
        try:
            return task_manager_agent.run(user_msg)
        except Exception:
            return "Command not recognized. Use: 'Add task <name>', 'Show tasks', or 'Analyze tasks'."

if __name__ == "__main__":
    print(task_manager_run("Add task Finish project slides"))
    print(task_manager_run("Show tasks"))
    print(task_manager_run("Analyze tasks"))
