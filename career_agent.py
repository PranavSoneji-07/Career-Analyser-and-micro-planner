import json
import ollama
import re
from web_tools import web_search
from micro_goal import micro_goal_planner

def extract_numeric_details(summary_text):
    """
    Extract cost, duration, and median_salary from a model summary.
    Handles pure JSON, JSON inside text, and plain text with ranges.
    """
    def avg_of_range(text):
        nums = [int(x) for x in re.findall(r"\d+", text.replace(",", ""))]
        if not nums:
            return None
        return sum(nums) // len(nums) if len(nums) > 1 else nums[0]

    # 1. Try to parse clean JSON
    try:
        return json.loads(summary_text)
    except:
        pass

    # 2. Try to extract JSON block inside text
    match = re.search(r"\{.*\}", summary_text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            pass

    # 3. Extract numbers directly from text
    details = {}

    cost_match = re.search(r"cost[^0-9]*([\d,]+(?:\s*-\s*[\d,]+)?)", summary_text, re.I)
    if cost_match:
        details["cost"] = avg_of_range(cost_match.group(1))

    duration_match = re.search(r"duration[^0-9]*([\d,]+(?:\s*-\s*[\d,]+)?)", summary_text, re.I)
    if duration_match:
        details["duration"] = avg_of_range(duration_match.group(1))

    salary_match = re.search(r"salary[^0-9]*([\d,]+(?:\s*-\s*[\d,]+)?)", summary_text, re.I)
    if salary_match:
        details["median_salary"] = avg_of_range(salary_match.group(1))

    return details if details else None
def analyze_and_recommend(name):
    print("\n\n\n=== Career Goals for you ===\n\n\n")
    # Load psychometric results
    with open("psychometric_results.json", "r") as f:
        results = json.load(f)

    scores = results[name]["Scores"]

    # Step 1: Get 3 career suggestions from LLaMA
    prompt = f"""
    Based on these psychometric scores {scores}, suggest 3 career options.
    Just give the names, no explanation.
    """
    response = ollama.chat(model="llama2", messages=[
        {"role": "system", "content": "You are a career counselor."},
        {"role": "user", "content": prompt}
    ])
    careers_text = response['message']['content']
    careers = [c.strip("-• ") for c in careers_text.split("\n") if c.strip()][:4]

    print(f"\n Suggested careers for {name}: {'\n '.join(careers)}\n")

    # Step 2: Web Search for each career
    final_report = {}
    for career in careers:
        query = f"{career} average education cost, duration, and median salary after 2-3 years"
        search_results = web_search(query)



        # Step 3: Summarize with LLaMA
        context = "\n".join([res["body"] for res in search_results if "body" in res])
        summary_prompt = f"""
        Here are some web results about {career}:
        {context}

        Summarize and give:
        - Average education cost
        - Typical duration of study/training
        - Median salary after 2-3 years
        Return in JSON with keys: cost, duration, median_salary
        DO NOT GIVE EXPLANATION JUST DATA(NUMBERS) FOR EACH KEY ANF EACH CAREER
        """

        summary_response = ollama.chat(model="llama2", messages=[
            {"role": "system", "content": "You are a career research assistant."},
            {"role": "user", "content": summary_prompt}
        ])

        try:
            final_report[career] = json.loads(summary_response['message']['content'])
        except:
            final_report[career] = {"summary": summary_response['message']['content']}

    # Save career analysis
    with open(f"{name}_career_report.json", "w") as f:
        json.dump(final_report, f, indent=4)

    # 🎨 Print in readable format
    print(f"\n Career Report for {name}\n" + "-"*50)
    
    for i, (career, info) in enumerate(final_report.items(), 1):
        # Skip entries like "Certainly..."
        if "Certainly" in career:
            continue  

        # Use extractor
        result = extract_numeric_details(info.get("summary", ""))  
        print(f"\nOption {i-1}: {career}")
        if result:
            print(f" Average Cost: {result.get('cost', 'N/A')}")
            print(f" Duration: {result.get('duration', 'N/A')}")
            print(f" Median Salary (2-3 yrs): {result.get('median_salary', 'N/A')}")
        else:
            print(" Could not extract numbers.")

    print(f"\n Full career report saved as {name}_career_report.json\n")
    micro_goal_planner(final_report)



if __name__ == "__main__":
    student_name = input("Enter student name to analyze: ")
    analyze_and_recommend(student_name)
