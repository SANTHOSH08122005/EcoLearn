from quizapp.helpers.quiz_generator import generate_questions

if __name__ == "__main__":
    questions = generate_questions("physics", "chip", 2)
    print(questions)
