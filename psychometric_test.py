import json
from career_agent import analyze_and_recommend
# Questions for the psychometric test
questions = [
    "I enjoy working with numbers and data.",
    "I like solving logical puzzles.",
    "I feel comfortable leading a team.",
    "I prefer working in groups rather than alone.",
    "I find it easy to communicate my ideas clearly.",
    "I enjoy working with technology and computers.",
    "I am interested in creative activities like art, music, or writing.",
    "I stay calm under pressure.",
    "I like planning and organizing tasks.",
    "I prefer practical hands-on work rather than theoretical work.",
    "I am interested in helping others with their problems.",
    "I like doing research and finding new knowledge.",
    "I prefer a structured and routine lifestyle.",
    "I can adapt quickly to new situations.",
    "I enjoy learning new skills frequently.",
    "I prefer jobs with high financial rewards over passion.",
    "I value job stability and security.",
    "I enjoy taking calculated risks.",
    "I like teaching or explaining things to others.",
    "I am motivated by recognition and achievement.",
    "I prefer flexibility in my schedule.",
    "I am comfortable working long hours for my goals.",
    "I enjoy outdoor or field work.",
    "I like analyzing global issues and trends.",
    "I prefer creating strategies over executing them."
]

# Function to conduct the test
def conduct_test():
    print("=== Psychometric & Aptitude Test ===")
    name = input("Enter your name: ").strip()
    
    responses = []
    print("\nRate each statement from 1 (Strongly Disagree) to 5 (Strongly Agree):\n")
    
    for i, q in enumerate(questions, 1):
        while True:
            try:
                ans = int(input(f"{i}. {q} "))
                if 1 <= ans <= 5:
                    responses.append(ans)
                    break
                else:
                    print("Please enter a number between 1 and 5.")
            except ValueError:
                print("Invalid input. Enter a number between 1 and 5.")
    
    # Simple scoring logic (you can enhance this later)
    scores = {
        "Analytical": responses[0] + responses[1] + responses[11] + responses[23],
        "Leadership": responses[2] + responses[7] + responses[13] + responses[19],
        "Creativity": responses[6] + responses[14] + responses[20],
        "Social": responses[3] + responses[4] + responses[10] + responses[18],
        "Practical": responses[9] + responses[16] + responses[22],
    }
    
    result = {
        "Name": name,
        "Responses": responses,
        "Scores": scores
    }

    # Save results in a JSON file
    try:
        with open("psychometric_results.json", "r") as file:
            all_results = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        all_results = {}

    all_results[name] = result

    with open(f"psychometric_results.json", "a") as file:
        json.dump(all_results, file, indent=4)

    print(f"\nResults saved for {name} in psychometric_results.json")
    print("\nYour Scores:")
    for trait, score in scores.items():
        print(f"- {trait}: {score}")
    return name


if __name__ == "__main__":
    student_name = conduct_test()
    analyze_and_recommend(student_name)
