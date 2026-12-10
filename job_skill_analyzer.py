"""
Python 3080 Semester Project
Kelli Jumer
Dec. 11th, 2026
Description: Find what skills employers ask for most in Computer Science job postings.

*IMPORTANT*
Before running:
    1. Download postings.csv from the Kaggle dataset "LinkedIn Job Postings (2023-2024)"
    2. Put postings.csv in the same folder as this file.

Part I - The skill lists
Part II - Reading the data and counting skills
Part III - The menu you use to run the program
"""

import csv
import os
from collections import Counter

import matplotlib.pyplot as plt

DATA_FILE = "postings.csv"


# *************************************************************************************************************
# PART I - THE SKILL LISTS
# *************************************************************************************************************

# Each skill has a list of ways it can be written in a job posting
SKILLS = {
    # Programming languages
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "C++": ["c++", "cpp"],
    "C#": ["c#"],
    "SQL": ["sql"],
    "Go": ["golang"],
    "Rust": ["rust"],
    "Ruby": ["ruby"],
    "PHP": ["php"],
    "Swift": ["swift"],
    "Kotlin": ["kotlin"],
    "Scala": ["scala"],
    "Bash": ["bash", "shell scripting"],
    "MATLAB": ["matlab"],

    # Web development
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Angular": ["angular", "angularjs"],
    "Vue": ["vue", "vue.js", "vuejs"],
    "Node.js": ["node.js", "nodejs"],
    "Django": ["django"],
    "Flask": ["flask"],
    "Spring Boot": ["spring boot"],
    ".NET": [".net", "asp.net"],
    "APIs": ["api", "apis", "rest api", "restful"],

    # Data and AI
    "Tableau": ["tableau"],
    "Power BI": ["power bi", "powerbi"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Spark": ["spark", "pyspark"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "neural network", "neural networks"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "Generative AI": ["generative ai", "genai", "llm", "llms", "large language model"],

    # Databases
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"],
    "NoSQL": ["nosql"],

    # Cloud and DevOps
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["gcp", "google cloud"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Terraform": ["terraform"],
    "CI/CD": ["ci/cd", "continuous integration"],
    "Git": ["git", "github", "gitlab"],
    "Linux": ["linux", "unix"],

    # Security and IT
    "Cybersecurity": ["cybersecurity", "cyber security", "information security"],
    "Networking": ["networking", "tcp/ip", "dns"],
    "Active Directory": ["active directory"],

    # Ways of working
    "Agile/Scrum": ["agile", "scrum"],
    "Testing": ["unit testing", "unit tests", "test automation", "qa"],

    # Soft skills
    "Communication": ["communication"],
    "Problem Solving": ["problem solving", "problem-solving"],
    "Teamwork": ["teamwork", "collaboration", "collaborate"],
}


# Some skills are also normal words (R is a language, the letter 'r' shows up everywhere)
CASE_SENSITIVE_SKILLS = {
    "R": ["R"],
    "C": ["C"],
    "Excel": ["Excel", "EXCEL"],
    "React": ["React", "React.js", "reactJS"]
}


# If a job title contains any of these words, it will count as a CompSci job
# The spaces around short words like "ai" stop them from matching inside longer words
# The program checks the roles from top to bottom and uses the first one that matches
ROLES = {
    "Data & AI": ["data scien", "data engineer", "data analy", "machine learning",
                  " ml ", " ai ", "artificial intelligence", "business intelligence"],
    "Cybersecurity": ["security engineer", "security analyst", "cyber",
                      "information security", "penetration test"],
    "Cloud & DevOps": ["devops", "site reliability", " sre ", "cloud", "platform engineer"],
    "Web & Mobile": ["front end", "frontend", "front-end", "back end", "backend",
                     "back-end", "full stack", "fullstack", "full-stack",
                     "web developer", " ios ", "android", "mobile developer"],
    "QA & Testing": [" qa ", "quality assurance", "test engineer", " sdet "],
    "IT & Support": [" it ", "help desk", "helpdesk", "service desk", "desktop support",
                     "technical support", "system administrator",
                     "systems administrator", "network engineer",
                     "network administrator", "database administrator"],
    "Software Engineering": ["software", "developer", "programmer",
                             "solutions architect", "systems engineer"],
} # some words are cut short so they can match several versions of the same job title at once


# Job titles with these words are skipped, even if they matched a role above
EXCLUDE_WORDS = ["sales", "recruit", "business develop", "real estate", "nurse", "marketing",
                 "account executive", "account manager", "talent"]


# *************************************************************************************************************
# PART II - READING THE DATA AND COUNTING SKILLS
# *************************************************************************************************************

def clean_text(text, make_lowercase=True):
    if make_lowercase:
        text = text.lower()

    # turn punctuation into spaces so "Python," becomes " python "
    for symbol in [",", ";", ":", "(", ")", "[", "]", "!", "?", '"', "/", "|", "*", "\n", "\t"]:
        text = text.replace(symbol, " ")

    # Add a space at start and end, remove periods at end
    text = " " + text + " "
    text = text.replace(". ", " ")
    return text

def has_skill(text, ways_to_write):
    # Return true is any version of skill appears in the text as a whole word
    for word in ways_to_write:
        search_for = " " + clean_text(word, make_lowercase=False).strip() + " " # spaces around the word stop "java" from matching "javascript"
        if search_for in text:
            return True
    return False

def find_skills(description):
    # Return a list of every skill mentioned in  a job description
    lowercase_text = clean_text(description)
    original_text = clean_text(description, make_lowercase=False)

    found = []
    for skill in SKILLS:
        if has_skill(lowercase_text, SKILLS[skill]):
            found.append(skill)
    for skill in CASE_SENSITIVE_SKILLS:
        if has_skill(original_text, CASE_SENSITIVE_SKILLS[skill]):
            found.append(skill)
    return found

def get_role(title):
    # Return the role for a job title, or None if it isn't a CS job
    title = clean_text(title)

    for word in EXCLUDE_WORDS:
        if word in title:
            return None

    for role in ROLES:
        for word in ROLES[role]:
            if word in title:
                return role
    return None

def get_salary(row):
    # Return the yearly salary from a CSV row, or None if there isn't a usable one
    try:
        salary = float(row["normalized_salary"])
    except ValueError:
        return None # salary was blank

    # Salaries outside this range are almost always typos
    if salary < 15000 or salary > 1000000:
        return None
    return salary


class JobPosting:
    # Stores the info for one job posting

    def __init__(self, title, company, level, salary, role, skills):
        self.title = title
        self.company = company
        self.salary = salary
        self.role = role
        self.skills = skills
        if level == "":
            self.level = "Not listed"
        else:
            self.level = level

def load_postings(filename):
    # Read CSV file and return a list of JobPosting objects
    csv.field_size_limit(10000000) # some job descriptions are very long

    postings = []
    rows_read = 0

    with open(filename, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows_read = rows_read + 1
            if rows_read % 10000 == 0:
                print(" ...read", rows_read, "rows") # this takes some time! multiprocessing would make it faster

            role = get_role(row["title"])
            if role is None:
                continue # not a CompSci job, so skip

            description = row["description"] + " " + row["skills_desc"]
            posting = JobPosting(
                title=row["title"],
                company=row["company_name"],
                level=row["formatted_experience_level"],
                salary=get_salary(row),
                role=role,
                skills=find_skills(description),
            )
            postings.append(posting)
    print("Read", rows_read, "postings and kept", len(postings), "Computer Science jobs.")
    return postings


class SkillAnalyzer:
    # Counts the skills in a group of job postings and answers questions about them

    def __init__(self, postings):
        self.postings = postings

        # A counter is a dictionary that counts things
        self.skill_counts = Counter()
        for posting in postings:
            for skill in posting.skills:
                self.skill_counts[skill] += 1

    def filter(self, role=None, level=None):
        # Return a new SkillAnalyzer with only the postings that match
        matching = []
        for posting in self.postings:
            if role is not None and posting.role != role:
                continue
            if level is not None and posting.level != level:
                continue
            matching.append(posting)
        return SkillAnalyzer(matching)

    def get_roles(self):
        # Return a sorted list of the roles in these postings
        roles = []
        for posting in self.postings:
            if posting.role not in roles:
                roles.append(posting.role)
        roles.sort()
        return roles

    def get_levels(self):
        # Return a sorted list of the experience level in these postings
        levels = []
        for posting in self.postings:
            if posting.level not in levels:
                levels.append(posting.level)
        levels.sort()
        return levels

    def percent(self, skill):
        # Return the % of postings that mention a skill
        if len(self.postings) == 0:
            return 0
        return self.skill_counts[skill] / len(self.postings) * 100

    def top_skills(self, how_many=15):
        # Return the most common skills as a list of (skill, count, percent)
        results = []
        for skill, count in self.skill_counts.most_common(how_many):
            results.append((skill, count, self.percent(skill)))
        return results

    def skill_gap(self, my_skills, how_many=10):
        # Compare user's skills to what employers want
        # Return two lists: the skills you have, and the top skills you're missing
        have = []
        missing = []
        for skill, count in self.skill_counts.most_common():
            if skill in my_skills:
                have.append((skill, count, self.percent(skill)))
            elif len(missing) < how_many:
                missing.append((skill, count, self.percent(skill)))
        return have, missing

    def salary_by_skill(self, min_postings=20):
        # For each skill, compare the average salary of postings that mention it to the average salary of postings that don't
        results = []
        for skill in self.skill_counts:
            with_skill = []
            without_skill = []
            for posting in self.postings:
                if posting.salary is None:
                    continue
                if skill in posting.skills:
                    with_skill.append(posting.salary)
                else:
                    without_skill.append(posting.salary)

            if len(with_skill) < min_postings or len(without_skill) < min_postings:
                continue # skip skills with too few salaries to give a fair average

            average_with = sum(with_skill) / len(with_skill)
            average_without = sum(without_skill) / len(without_skill)
            difference = average_with - average_without
            results.append((skill, average_with, average_without, difference, len(with_skill)))

        results.sort(key=lambda row: row[3], reverse=True) # sort so biggest salary difference is first
        return results

    def plot_top_skills(self, title, filename="top_skills.png"):
        # Save a bar chart of the 15 most common skills
        names = []
        percents = []
        for skill, count, percent in self.top_skills(15):
            names.append(skill)
            percents.append(percent)

        # reverse lists so most common is at top of chart
        names.reverse()
        percents.reverse()

        plt.figure(figsize=(8,6))
        plt.barh(names, percents, color="#2a78d6")
        plt.xlabel("% of postings that mention the skill")
        plt.title(title + " (" + str(len(self.postings)) + " postings)")
        plt.tight_layout()
        plt.savefig(filename)
        plt.close()
        print("Chart saved as", filename)


# *************************************************************************************************************
# PART III - THE MENU
# *************************************************************************************************************

def print_skills(skills, heading):
    # Print a numbered list of (skill, count,, percent) rows
    print()
    print(heading)
    print("-" * len(heading))
    if len(skills) == 0:
        print("nothing to show.")

    rank = 1
    for skill, count, percent in skills:
        print(f"{rank}. {skill} - {round(percent, 1)}% of postings ({count} postings)")
        rank = rank + 1

def show_top_skills(analyzer):
    print_skills(analyzer.top_skills(15), "Top 15 skills")

def show_skills_by_role(analyzer):
    for role in analyzer.get_roles():
        role_analyzer = analyzer.filter(role=role)
        heading = role + " (" + str(len(role_analyzer.postings)) + " postings)"
        print_skills(role_analyzer.top_skills(5), heading)

def show_skill_gap(analyzer):
    print()
    typed = input("Type your skills, separated by commas (example: Python, SQL, Git): ")

    # match what the user typed to the skill names in PART I
    all_skill_names = list(SKILLS) + list(CASE_SENSITIVE_SKILLS)
    my_skills = []
    for item in typed.split(","):
        item = item.strip()
        found = False
        for name in all_skill_names:
            if item.lower() == name.lower():
                my_skills.append(name)
                found = True
        if not found and item != "":
            print("Skipped", item, "- not found in skill list.")

    have, missing = analyzer.skill_gap(my_skills)
    print_skills(have, "Skills you HAVE")
    print_skills(missing, "Top skills to LEARN next")

def show_salary_by_skill(analyzer):
    results = analyzer.salary_by_skill()
    if len(results) == 0:
        print("Not enough postings with salaries to compare.")
        return

    print()
    print("Average yearly salary for postings WITH each skill vs. WITHOUT it")
    print("------------------------------------------------------------------")
    for skill, average_with, average_without, difference, count in results[:10]:
        print(f"{skill}: ${round(average_with):,} with, ${round(average_without):,} without "
              f"(difference: {round(difference):+,}, from {count} postings)")
    print("Note: this shows a connection, not proof that the skill causes higher pay.")

def choose_option(options, question):
    # Show a numbered list of options.
    # Returns the chose option, or None for "All"
    print()
    print(question)
    print("0. All")
    number = 1
    for option in options:
        print(f"{number}. {option}")
        number = number + 1

    choice = input("Choose a number: ")
    if choice.isdigit():
        choice = int(choice)
        if choice >= 1 and choice <= len(options):
            return options[choice - 1]
    return None

# **MAIN**
def main():
    if not os.path.exists(DATA_FILE):
        print("Can't find", DATA_FILE, "- download it from Kaggle and put it in this folder.")
        return

    all_jobs = SkillAnalyzer(load_postings(DATA_FILE))
    current = all_jobs # the postings we're looking at now
    current_name = "All CompSci jobs"

    # Menu! will have the option to look at top skills, salaries, and filter
    while True:
        print()
        print(f"===== Viewing: {current_name} ({len(current.postings)} postings) ====")
        print("1. Top skills")
        print("2. Top skills by role")
        print("3. My skill gap")
        print("4. Salary by skill")
        print("5. Save a chart of the top skills")
        print("6. Filter by role / experience levels")
        print("0. Quit")
        choice = input("Choose: ")

        if choice == "1":
            show_top_skills(current)
        elif choice == "2":
            show_skills_by_role(current)
        elif choice == "3":
            show_skill_gap(current)
        elif choice == "4":
            show_salary_by_skill(current)
        elif choice == "5":
            current.plot_top_skills("Most requested skills: " + current_name)
        elif choice == "6":
            role = choose_option(all_jobs.get_roles(), "Which role?")
            level = choose_option(all_jobs.get_levels(), "Which experience level?")
            current = all_jobs.filter(role=role, level=level)
            if role is None and level is None:
                current_name = "All CS jobs"
            elif level is None:
                current_name = role
            elif role is None:
                current_name = level
            else:
                current_name = role + " / " + level
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid menu choice. Please choose one of the numbers on the menu.")

main()