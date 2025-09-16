import ollama
import json
def micro_goal_planner(final_report):
    print("\n\n\n === 5 day starter plan === \n\n\n")
    """
    Filter valid careers, ask user to select one, and generate a 5-day micro-goal plan.
    """
    # Filter careers (skip any containing 'Certainly')
    career_options = [c for c in final_report.keys() if "Certainly" not in c]
    if not career_options:
        print("No valid career options available for micro-goal planning.")
        return

    print("\nSelect a career to generate a 5-day starter plan:")
    for idx, c in enumerate(career_options, 1):
        print(f"{c}")

    # Ask user for choice
    choice = int(input("\nEnter the number of your chosen career: "))
    selected_career = career_options[choice - 1]

    # Prompt LLaMA for 5-day tasks
    prompt = f"""
    You are a career coach. For someone starting the career: {selected_career}, 
    create a 5-day starter plan you have to assume the person does not know anything about {selected_career} and is a fresher with small daily actionable tasks to get started.
    Return only in JSON with keys: Day 1, Day 2, Day 3, Day 4, Day 5, 
    and for each day provide one actionable task.
    """
    
    response = ollama.chat(model="llama2", messages=[
        {"role": "system", "content": "You are a micro-goal planner."},
        {"role": "user", "content": prompt}
    ])
    
    try:
        tasks = json.loads(response['message']['content'])
    except:
        tasks = {"summary": response['message']['content']}
    
    print(f"\n 5-Day Micro-Goal Plan for {selected_career}\n" + "-"*50)
    for day, task in tasks.items():
        print(f"{day}: {task}")
    
    # Save micro-goal plan
    with open(f"{selected_career}_5day_plan.json", "w") as f:
        json.dump(tasks, f, indent=4)
    
    print(f"\n 5-day micro-goal plan saved as {selected_career}_5day_plan.json\n")
