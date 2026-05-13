import time

import pandas as pd
import os

print("Opening the challenges file...")
questions_file_name: str = "./../question-links.csv"
question_details = pd.read_csv(
    filepath_or_buffer= questions_file_name,
    header=0
)

print("Navigating into appropriate directory...")
os.chdir("../")
os.chdir("scrapings")

print("Working through challenges...")
for index, row in question_details.iterrows():
    category_title: str = row["Category"]
    challenge_title: str = row["Challenge"]
    challenge_order: str = str(row["Challenge-Order"]).zfill(3)
    challenge_directory: str = challenge_order + "--" + challenge_title
    challenge_link: str = row["Challenge-Link"]

    print(f"\tWorking on {challenge_title} -- {challenge_order}...")
    os.chdir(category_title)
    os.chdir(challenge_directory)

    if os.path.isfile("solutions.md"):
        print("\t\tRemoving old 'solutions.md'...")
        os.remove("solutions.md")

    if os.path.isfile("solutions--java.md"):
        print("\t\tRemoving old 'solutions--java.md'...")
        os.remove("solutions--java.md")

    if os.path.isfile("solutions-java--fixed.md"):
        print("\t\tRenaming Java solutions file...")
        os.rename("solutions-java--fixed.md", "solutions-java.md")

    if os.path.isfile("solutions-python--fixed.md"):
        print("\t\tRenaming Python solutions file...")
        os.rename("solutions-python--fixed.md", "solutions-python.md")

    os.chdir("../../")
    time.sleep(5)