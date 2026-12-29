import re
import json


from langchain.tools import tool
from src.rag_pipeline import get_answer

def validate_quiz(quiz_text):

    questions = re.split(
        r"(?im)^\s*Question\s+\d+\s*:",
        quiz_text
    )

    questions = [
        question.strip()
        for question in questions[1:]
    ]

    if len(questions) != 5:
        return False

    for question in questions:

        options = re.findall(
            r"(?im)^\s*([A-D])\)",
            question
        )

        answers = re.findall(
            r"(?im)^\s*Correct Answer:\s*([A-D])\s*$",
            question
        )

        if len(options) != 4 or len(set(options)) != 4:
            return False

        if len(answers) != 1:
            return False

        explanations = re.findall(
            r"(?im)^\s*Explanation:",
            question
        )

        if len(options) != 4:
            return False

        if len(answers) != 1:
            return False

        if len(explanations) != 1:
            return False

    return True

def validate_study_plan(study_plan, expected_days):

    day_numbers = re.findall(
        r"(?im)^\s*(?:#{1,6}\s*)?(?:\*\*)?Day\s+(\d+)",
        study_plan
    )

    day_numbers = [int(day) for day in day_numbers]

    expected_sequence = list(range(1, expected_days + 1))

    return day_numbers == expected_sequence

def validate_flashcards(flashcards):

    card_numbers = re.findall(
        r"(?im)^\s*(?:#{1,6}\s*)?(?:\*\*)?Card\s+(\d+)\b",
        flashcards
    )

    card_numbers = [int(number) for number in card_numbers]

    if card_numbers != [1, 2, 3, 4, 5]:
        return False

    cards = re.split(
        r"(?im)^\s*(?:#{1,6}\s*)?(?:\*\*)?Card\s+\d+\s*:?(?:\*\*)?\s*$",
        flashcards
    )

    cards = [
        card.strip()
        for card in cards[1:]
    ]

    if len(cards) != 5:
        return False

    questions = []

    for card in cards:

        question = re.search(
            r"(?im)^\s*Question:\s*(.+)$",
            card
        )

        answer = re.search(
            r"(?im)^\s*Answer:\s*(.+)$",
            card
        )

        if not question or not answer:
            return False

        questions.append(question.group(1).strip().lower())

    if len(set(questions)) != 5:
        return False

    return True

def create_agent_tools(vector_store):

    @tool
    def search_study_material(query: str) -> str:
        """
        Search the uploaded study materials and return
        an answer supported by relevant document sources.
        """

        result = get_answer(query, vector_store)

        return json.dumps(
            result, 
            ensure_ascii=False,
            default=float
        )

    @tool
    def generate_quiz(topic: str) -> str:
        """
        Generate a short quiz about a topic using the uploaded
        study materials as the knowledge source.
        """

        result = get_answer(
            topic,
            vector_store
        )

        if not result["sources"]:
            return "I couldn't find enough information in the study material to create a quiz."

        quiz_prompt = f"""
        You are an expert quiz generator.

        Requested topic:
        {topic}

        Create exactly 5 multiple-choice questions focused
        specifically on the requested topic.

        Study material:
        {chr(10).join(source["content"] for source in result["sources"])}

        Strict requirements:

        1. Every question must directly test the requested topic.
        2. Do not include unrelated concepts.
        3. Each question must test a different concept or aspect.
        4. Use only information explicitly supported by the study material.
        5. Do not invent facts, examples, or explanations.
        6. Each question must have exactly 4 options (A, B, C, D).
        7. Only one option must be correct.
        8. Include the correct answer and a short explanation.
        9. Avoid repetitive questions and nearly identical answers.
        10. Cover different aspects of the requested topic.

        If the material does not contain enough information
        for 5 distinct questions, do not introduce unrelated topics.

        Format:

        Question 1:
        A) ...
        B) ...
        C) ...
        D) ...

        Correct Answer: ...
        Explanation: ...

        Continue until Question 5.
        """

        from src.answer_evaluator import llm
        from time import perf_counter

        quiz_start = perf_counter()
        print("QUIZ: Starting first Gemini call...")

        quiz_response = llm.invoke(quiz_prompt)

        print(
            "QUIZ: First Gemini call completed in",
            round(perf_counter() - quiz_start, 2),
            "seconds"
        )

        quiz_text = quiz_response.text.strip()

        is_valid = validate_quiz(quiz_text)

        if not is_valid:

            retry_prompt = quiz_prompt + """

                IMPORTANT:
                Your previous response failed the quiz structure validation.

                Ensure that:
                1. There are exactly 5 questions.
                2. Each question has exactly 4 options (A, B, C, D).
                3. Each question has exactly one Correct Answer field.
                4. Each question has exactly one Explanation field.

                Generate exactly 5 questions numbered Question 1 through Question 5.
                Do not include an introduction or closing sentence.
            """

            retry_start = perf_counter()
            print("QUIZ: Starting retry Gemini call...")
            quiz_response = llm.invoke(retry_prompt)
            print(
                "QUIZ: Retry Gemini call completed in",
                round(perf_counter() - retry_start, 2),
                "seconds"
            )

            quiz_text = quiz_response.text.strip()

            is_valid = validate_quiz(quiz_text)

        if not is_valid:
            return "Quiz generation failed: the model could not generate exactly 5 questions."

        return {
            "study_plan": quiz_text,
            "source_mode": "PDF"
        }
    
    @tool
    def generate_flashcards(topic: str) -> str:
        """
        Generate study flashcards about a topic using
        the uploaded study materials.
        """

        result = get_answer(
            f"{topic} fundamental concepts, definitions, mechanisms, "
            f"and core principles",
            vector_store
        )

        if not result["sources"]:
            return "I couldn't find relevant information in the study material."

        flashcard_prompt = f"""
        You are an expert study flashcard generator.

        Requested topic:
        {topic}

        Create exactly 5 study flashcards focused specifically
        on the requested topic.

        Strict requirements:

        1. Every question must directly test the requested topic.
        2. Do not include unrelated concepts or other ML topics.
        3. Each card must test a different concept or aspect
           of the requested topic.
        4. Use only information explicitly supported by the
           provided study material.
        5. Do not invent facts or examples.
        6. If the material does not contain enough information
           for 5 distinct cards, do not introduce unrelated topics.

        Study material:
        {chr(10).join(source["content"] for source in result["sources"])}

        Format:

        Card 1:
        Question: ...
        Answer: ...

        Continue until Card 5.

        Keep questions concise and answers informative.
        """

        from src.answer_evaluator import llm

        flashcard_response = llm.invoke(flashcard_prompt)

        flashcards = flashcard_response.text

        is_valid = validate_flashcards(flashcards)

        if not is_valid:

            retry_prompt = flashcard_prompt + """

            IMPORTANT:
            Your previous response did not contain exactly 5 cards.
            Generate exactly 5 cards, numbered Card 1 through Card 5.
            Do not include an introduction or closing sentence.
            """

            flashcard_response = llm.invoke(retry_prompt)

            flashcards = flashcard_response.text

            is_valid = validate_flashcards(flashcards)

            if not is_valid:
                return "Flashcard generation failed: cards must contain exactly 5 distinct questions with answers."

        return flashcards

   
    @tool
    def explain_concept(topic: str) -> str:
        """
        Explain a study concept using relevant uploaded materials
        and clearly separated general knowledge.
        """

        result = get_answer(topic, vector_store)

        available_material = "\n".join(
            source["content"] for source in result["sources"]
        )

        material_available = (
            bool(available_material.strip())
            and "I don't know based on the provided study material"
            not in result["answer"]
            and bool(result["sources"])
        )

        if material_available:
            material_available = check_topic_relevance(
                topic,
                available_material
            )

        if material_available:

            source_context = f"""
            RELEVANT UPLOADED STUDY MATERIAL:

            {available_material}

            Create TWO clearly separated sections in your explanation.

            SECTION 1: From Your Uploaded Material

            - Explain only facts, definitions, concepts, and examples
            directly supported by the provided material.
            - Do not add historical details or technical claims
            that are absent from the material.
            - Do not infer unsupported information.
            - If the material provides limited information,
              explain only what it actually contains.
            - Every factual statement in this section must be directly
            traceable to the provided study material.
            - Do not use your pretrained knowledge to fill gaps,
              correct, expand, or reinterpret the material.
            - If a detail is not explicitly supported by the retrieved
            text, leave it out.

            SECTION 2: Additional Explanation

            - Supplement the topic using accurate general knowledge.
            - Explain concepts that help the student understand
            the material more deeply.
            - Clearly label supplementary examples and information.
            - Never present supplementary information as content
              taken from the uploaded PDF.
            """

        else:

            source_context = """
            No sufficiently relevant information was found in
            the uploaded study materials.

            Create ONE section titled:

            Explanation Using General Knowledge

            Explain the requested concept using accurate general
            knowledge.

            Do not mention or use unrelated uploaded material.
            Do not claim that the explanation is based on a PDF.
            """

        explanation_prompt = f"""
        You are a patient and knowledgeable study tutor.

        Requested concept: {topic}

        {source_context}

        General requirements:

        1. Explain the topic step by step.
        2. Use simple language suitable for beginners.
        3. Explain important technical terms.
        4. Include relevant examples where helpful.
        5. Do not introduce unrelated concepts.
       6. Do not invent facts.
       7. Keep the explanation clear and well structured.
       8. Strictly maintain the distinction between
         PDF-supported information and general knowledge.

        """

        from src.answer_evaluator import llm

        response = llm.invoke(explanation_prompt)
        return response.text.strip()

    
    @tool
    def explain_mistake(question: str, student_answer: str) -> str:
        """
        Analyse a student's incorrect answer and explain
        the mistake using the uploaded study materials.
        """

        result = get_answer(question, vector_store)

        if not result["sources"]:
            return "I couldn't find relevant information in the uploaded study material to evaluate this answer."

        evaluation_prompt = f"""
        You are a patient study tutor.

        Question:
        {question}

        Student's Answer:
        {student_answer}

        Study Material:
        {chr(10).join(source["content"] for source in result["sources"])}

        Your task:

        1. Evaluate the student's answer using only the study material.
        2. Identify what the student got right.
        3. Clearly explain any incorrect or missing information.
        4. Provide the correct explanation.
        5. Use simple, beginner-friendly language.
        6. Do not invent facts.

        Be constructive and help the student learn.
        """

        from src.answer_evaluator import llm

        response = llm.invoke(evaluation_prompt)

        return response.text.strip()

    def check_topic_relevance(topic, retrieved_material):

        from src.answer_evaluator import llm

        prompt = f"""
        You are a strict academic relevance evaluator.

        Determine whether the provided study material is
        substantially relevant to the requested study topic.

        Requested topic:
        {topic}

        Retrieved material:
        {retrieved_material}

        Rules:
        1. Evaluate actual subject relevance, not just shared keywords.
        2. Broad connections between subjects do not count as relevance.
        3. Material about evolutionary game theory is NOT relevant
        to a general human physiology study plan unless it
        directly explains a requested physiological concept.
        4. Return true only when the material directly supports
        learning the requested topic.
        5. Return false when the material is unrelated.

        Return ONLY valid JSON:

        {{
            "relevant": true
        }}

        or

        {{
            "relevant": false
        }}
        """

        response = llm.invoke(prompt)

        try:
            result = json.loads(response.text.strip())
            return result.get("relevant") is True

        except (json.JSONDecodeError, AttributeError):
            return False

    @tool
    def create_study_plan(topic: str, days: int) -> str:
        """
        Create a structured study plan using uploaded materials
        and general knowledge when necessary.
        """

        if not topic.strip():
            return "Please provide a topic for the study plan."

        if days < 1:
            return "The study plan must be at least 1 day long."

        if days > 30:
            return "Study plans are limited to a maximum of 30 days."

        result = get_answer(topic, vector_store)

        available_material = "\n".join(
            source["content"] for source in result["sources"]
        )

        material_available = (
            bool(available_material.strip())
            and "I don't know based on the provided study material"
            not in result["answer"]
            and bool(result["sources"])
        )

        if material_available:

            material_available = check_topic_relevance(
                topic,
                available_material
            )
        if material_available:

            source_context = f"""
            Relevant information from uploaded PDFs:

            {available_material}

            Use this information as the foundation of the study plan.
            Supplement missing concepts with accurate general knowledge.
            Clearly distinguish supplementary concepts from PDF-based content.
            """

        else:

            source_context = """
            No sufficiently relevant information was found in the uploaded PDFs.

            Create the study plan using accurate general knowledge.
            Do not claim that any information comes from uploaded PDFs.
            """

        study_prompt = f"""
        You are an expert study planner.

        Topic:
        {topic}

        {source_context}

        Create a structured {days}-day study plan.

        Requirements:

        1. Divide the topic into logical daily learning goals.
        2. Arrange concepts in a sensible learning order.
        3. Include revision activities.
        4. Include practice questions or self-assessment activities.
        5. Prioritize relevant uploaded study material when available.
        6.You may supplement missing information with accurate general knowledge.
        7.Clearly distinguish general knowledge from information supported by the uploaded material.
        8.Never present supplementary information as if it came from the uploaded PDF.
        9. Do not invent historical claims, examples, or technical details.
        10. Clearly identify which explanations or examples are supplementary.

        Clearly label each day and its learning objectives.
        """

        from src.answer_evaluator import llm

        response = llm.invoke(study_prompt)

        study_plan = response.text.strip()

        if not validate_study_plan(study_plan, days):

            retry_prompt = f"""
            Your previous study plan did not pass validation.

            Generate a corrected study plan for this topic: {topic}

            Requirements:
            - Generate exactly {days} days.
            - Number the days consecutively from Day 1 to Day {days}.
            - Do not skip or repeat any day.
            - Follow the original source-grounding instructions.

            Original instructions:
            {source_context}

            Previous plan:
            {study_plan}
            """

            retry_response = llm.invoke(retry_prompt)

            study_plan = retry_response.text.strip()

            if not validate_study_plan(study_plan, days):
                return (
                    f"Study plan validation failed after retry. "
                    f"Expected exactly {days} consecutive days. Please try again."
                )

        return {
            "study_plan": study_plan,
            "source_mode": (
                "PDF + General Knowledge"
                if material_available
                else "General Knowledge"
            )
        }
    
    return [
        search_study_material, 
        generate_quiz,
        generate_flashcards,
        explain_concept,
        explain_mistake,
        create_study_plan
    ]

if __name__ == "__main__":

    from src.pdf_loader import load_pdf
    from src.text_splitter import split_text
    from src.vector_store import create_vector_store

    text = load_pdf("data/documents/machine_learning.pdf")

    chunks = split_text(text)

    vector_store = create_vector_store(chunks)

    tools = create_agent_tools(vector_store)

    print("Available tools:")

    for agent_tool in tools:
        print(agent_tool.name)
        print(agent_tool.description)
        print("Input schema:", agent_tool.args_schema.model_json_schema())

    sample_quiz = """
    Question 1:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: A
    Explanation: Test explanation.

    Question 2:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: B
    Explanation: Test explanation.

    Question 3:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: C
    Explanation: Test explanation.

    Question 4:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: D
    Explanation: Test explanation.

    Question 5:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: A
    Explanation: Test explanation.
    """

    print(validate_quiz(sample_quiz))

    invalid_quiz = """
    Question 1:
    A) Option 1
    B) Option 2
    C) Option 3
    Correct Answer: A
    Explanation: Test.

    Question 2:
    A) Option 1
    B) Option 2
    C) Option 3
    D) Option 4
    Correct Answer: B
    Explanation: Test.
    """

    print("Invalid quiz validation:", validate_quiz(invalid_quiz))

    study_plan_tool = next(
        agent_tool for agent_tool in tools
        if agent_tool.name == "create_study_plan"
    )

    result = study_plan_tool.invoke({
        "topic": "supervised learning",
        "days": 1
    })

    print("\nStudy Plan Test:")
    print(result)

    print("\nStudy Plan Validation Tests:")

    valid_plan = """
    Day 1: Introduction
    Day 2: Main concepts
    Day 3: Revision
    """

    missing_day_plan = """
    Day 1: Introduction
    Day 3: Main concepts
    """

    duplicate_day_plan = """
    Day 1: Introduction
    Day 2: Main concepts
    Day 2: Revision
    """

    print("Valid plan:", validate_study_plan(valid_plan, 3))
    print("Missing day:", validate_study_plan(missing_day_plan, 3))
    print("Duplicate day:", validate_study_plan(duplicate_day_plan, 3))

    print("\nFlashcard Validation Tests:")

    valid_flashcards = """
    Card 1:
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 2:
    Question: What is a feature?
    Answer: An input variable used for prediction.

    Card 3:
    Question: What is a label?
    Answer: The target value predicted by a model.

    Card 4:
    Question: What is training?
    Answer: Adjusting a model using data.

    Card 5:
    Question: What is inference?
    Answer: Using a trained model to make predictions.
    """

    duplicate_flashcards = """
    Card 1:
    Question: What is supervised learning?
    Answer: Learning from labelled data.

    Card 2:
    Question: What is supervised learning?
    Answer: Learning from labelled examples.

    Card 3:
    Question: What is a feature?
    Answer: An input variable.

    Card 4:
    Question: What is a label?
    Answer: The target value.

    Card 5:
    Question: What is inference?
    Answer: Making predictions.
    """

    print("Valid flashcards:", validate_flashcards(valid_flashcards))
    print("Duplicate questions:", validate_flashcards(duplicate_flashcards))

    wrong_numbering = valid_flashcards.replace(
        "Card 2",
        "Card 3"
    )

    print(
        "Wrong numbering:",
        validate_flashcards(wrong_numbering)
    )