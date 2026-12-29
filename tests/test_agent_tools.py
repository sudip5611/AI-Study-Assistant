from src.agent_tools import (
    validate_quiz,
    validate_study_plan,
    validate_flashcards
)

def test_valid_study_plan():

    study_plan = """
    Day 1: Introduction to Machine Learning
    Learn the basic concepts.
    """

    assert validate_study_plan(study_plan, 1) == True

def test_invalid_study_plan():

    study_plan = """
    Day 1: Introduction
    Day 3: Advanced concepts
    """

    assert validate_study_plan(study_plan, 2) == False

def test_valid_flashcards():

    flashcards = """
    Card 1
    Question: What is machine learning?
    Answer: Learning patterns from data.

    Card 2
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 3
    Question: What is unsupervised learning?
    Answer: Finding patterns in unlabelled data.

    Card 4
    Question: What is reinforcement learning?
    Answer: Learning through rewards and penalties.

    Card 5
    Question: What is a feature?
    Answer: An input variable used for prediction.
    """

    assert validate_flashcards(flashcards) == True

def test_invalid_flashcards():

    flashcards = """
    Card 1
    Question: What is machine learning?
    Answer: Learning patterns from data.

    Card 2
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 3
    Question: What is unsupervised learning?
    Answer: Finding patterns in unlabelled data.

    Card 4
    Question: What is reinforcement learning?
    Answer: Learning through rewards and penalties.

    Card 5
    Question: What is a feature?
    """

    assert validate_flashcards(flashcards) == False

def test_valid_quiz():

    quiz = """
    Question 1: What is machine learning?
    A) Learning from data
    B) Writing programs manually
    C) Designing hardware
    D) Managing databases
    Correct Answer: A
    Explanation: Machine learning enables systems to learn patterns from data.

    Question 2: What is supervised learning?
    A) Learning without data
    B) Learning from labelled examples
    C) Learning through rewards only
    D) Manual programming
    Correct Answer: B
    Explanation: Supervised learning uses labelled examples.

    Question 3: What is unsupervised learning?
    A) Learning from labelled data
    B) Learning through rewards
    C) Finding patterns in unlabelled data
    D) Manual programming
    Correct Answer: C
    Explanation: It discovers structure in unlabelled data.

    Question 4: What is reinforcement learning?
    A) Learning through rewards and penalties
    B) Learning from labelled data
    C) Finding clusters only
    D) Manual programming
    Correct Answer: A
    Explanation: An agent learns through interaction with an environment.

    Question 5: What is a feature?
    A) The target value
    B) An input variable used for prediction
    C) A reward
    D) A dataset
    Correct Answer: B
    Explanation: Features are input variables used by a model.
    """

    assert validate_quiz(quiz) == True

def test_invalid_quiz():

    quiz = """
    Question 1: What is machine learning?
    A) Learning from data
    B) Writing programs manually
    C) Designing hardware
    D) Managing databases
    Correct Answer: A
    Explanation: Machine learning enables systems to learn patterns from data.
    """

    assert validate_quiz(quiz) == False

def test_duplicate_days_in_study_plan():

    study_plan = """
    Day 1: Introduction
    Day 2: Supervised learning
    Day 2: Unsupervised learning
    """

    assert validate_study_plan(study_plan, 3) == False

def test_duplicate_flashcard_questions():

    flashcards = """
    Card 1
    Question: What is machine learning?
    Answer: Learning patterns from data.

    Card 2
    Question: What is machine learning?
    Answer: Learning from examples.

    Card 3
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 4
    Question: What is unsupervised learning?
    Answer: Finding patterns in unlabelled data.

    Card 5
    Question: What is a feature?
    Answer: An input variable used for prediction.
    """

    assert validate_flashcards(flashcards) == False

def test_quiz_missing_explanation():

    quiz = """
    Question 1: What is machine learning?
    A. Learning from data
    B. Writing hardware
    C. Designing networks
    D. Managing databases
    Correct Answer: A
    """

    assert validate_quiz(quiz) == False

def test_invalid_flashcard_numbering():

    flashcards = """
    Card 1
    Question: What is machine learning?
    Answer: Learning patterns from data.

    Card 3
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 3
    Question: What is unsupervised learning?
    Answer: Finding patterns in unlabelled data.

    Card 4
    Question: What is a feature?
    Answer: An input variable.

    Card 5
    Question: What is a dataset?
    Answer: A collection of data.
    """

    assert validate_flashcards(flashcards) == False

def test_empty_flashcards():

    assert validate_flashcards("") == False

def test_empty_study_plan():

    assert validate_study_plan("", 3) == False

def test_empty_quiz():

    assert validate_quiz("") == False

def test_invalid_quiz_answer_option():

    quiz = """
    Question 1: What is machine learning?
    A. Learning from data
    B. Writing programs manually
    C. Deleting data
    D. None of these
    Correct Answer: E
    Explanation: Machine learning learns patterns from data.

    Question 2: What is supervised learning?
    A. Learning from labelled data
    B. Learning from unlabelled data
    C. Random guessing
    D. None of these
    Correct Answer: A
    Explanation: It uses labelled examples.

    Question 3: What is unsupervised learning?
    A. Learning from labelled data
    B. Finding patterns in unlabelled data
    C. Random guessing
    D. None of these
    Correct Answer: B
    Explanation: It discovers patterns in unlabelled data.

    Question 4: What is a feature?
    A. An input variable
    B. An output label
    C. A model
    D. A prediction
    Correct Answer: A
    Explanation: Features are inputs to a model.

    Question 5: What is a dataset?
    A. A collection of data
    B. A single prediction
    C. A model parameter
    D. An algorithm
    Correct Answer: A
    Explanation: A dataset contains data examples.
    """

    assert validate_quiz(quiz) == False

def test_study_plan_with_extra_days():

    study_plan = """
    Day 1: Introduction
    Day 2: Supervised Learning
    Day 3: Unsupervised Learning
    """

    assert validate_study_plan(study_plan, 2) == False

def test_study_plan_wrong_order():

    study_plan = """
    Day 1: Introduction
    Day 3: Unsupervised Learning
    Day 2: Supervised Learning
    """

    assert validate_study_plan(study_plan, 3) == False