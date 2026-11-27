# from transformers import pipeline

# # Step 1: Load the zero-shot classifier
# print("Loading improved zero-shot classifier...")
# classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

# # Step 2: Define your candidate labels (e.g., High, Medium, Low)
# candidate_labels = ["High", "Medium", "Low"]

# # Step 3: Define the petition text that you want to classify
# petition_text = """
# We are requesting urgent action on the environmental crisis that is impacting our community. Immediate intervention is needed to prevent further destruction to our ecosystems, wildlife, and public health.
# """

# # Step 4: Perform the zero-shot classification
# result = classifier(petition_text, candidate_labels)

# # Step 5: Check which label has the highest score (probability)
# print("Classification Result:")
# for label, score in zip(result['labels'], result['scores']):
#     print(f"{label}: {score:.4f}")

# # Identify which petition is classified as "High"
# high_level = result['labels'][0] if result['scores'][0] == max(result['scores']) else None
# if high_level == "High":
#     print("This petition is classified as High level.")
# else:
#     print("This petition is not classified as High level.")
from transformers import pipeline

# Load the improved zero-shot classifier
print("Loading high-accuracy zero-shot classifier...")
classifier = pipeline(
    "zero-shot-classification",
    model="MoritzLaurer/deberta-v3-large-zeroshot-v2.0"
)

# Ask user to input their complaint text
complaint_text = input("\nEnter your complaint text: ")

# Define possible levels
candidate_labels = ["High", "Medium", "Low"]

# Classify the complaint
result = classifier(complaint_text, candidate_labels)

# Print results
print("\n--- Classification Result ---")
for label, score in zip(result["labels"], result["scores"]):
    print(f"{label}: {score:.4f}")

# Show the top prediction
predicted_level = result["labels"][0]
confidence = result["scores"][0]
print(f"\nPredicted Level: {predicted_level} ({confidence:.2%} confidence)")
