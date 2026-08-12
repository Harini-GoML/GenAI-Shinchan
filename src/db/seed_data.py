"""
src/db/seed_data.py - deterministic, hand-authored seed rows for the
Shinchan structured knowledge database.

The structured database stores:
- Shinchan characters
- School activities
- Adventures

These records complement the unstructured knowledge base used by RAG.
"""

CHARACTERS = [
    {
        "name": "Shinnosuke Nohara",
        "role": "Main Character",
        "relationship": "Self",
        "personality": "Mischievous, playful, confident, and humorous",
    },
    {
        "name": "Misae Nohara",
        "role": "Mother",
        "relationship": "Mother of Shinchan",
        "personality": "Strict, caring, responsible, and short-tempered",
    },
    {
        "name": "Hiroshi Nohara",
        "role": "Father",
        "relationship": "Father of Shinchan",
        "personality": "Easygoing, hardworking, caring, and humorous",
    },
    {
        "name": "Himawari Nohara",
        "role": "Sister",
        "relationship": "Younger sister of Shinchan",
        "personality": "Curious, energetic, and attracted to shiny objects",
    },
    {
        "name": "Shiro",
        "role": "Pet",
        "relationship": "Family dog",
        "personality": "Loyal, intelligent, brave, and playful",
    },
    {
        "name": "Kazama Toru",
        "role": "Classmate",
        "relationship": "Friend and classmate",
        "personality": "Smart, serious, ambitious, and sometimes easily embarrassed",
    },
    {
        "name": "Nene Sakurada",
        "role": "Classmate",
        "relationship": "Friend and classmate",
        "personality": "Confident, expressive, and fond of playing house",
    },
    {
        "name": "Masao Sato",
        "role": "Classmate",
        "relationship": "Friend and classmate",
        "personality": "Shy, sensitive, nervous, and kind",
    },
    {
        "name": "Bo Suzuki",
        "role": "Classmate",
        "relationship": "Friend and classmate",
        "personality": "Quiet, unusual, thoughtful, and calm",
    },
    {
        "name": "Midori Yoshinaga",
        "role": "Teacher",
        "relationship": "Shinchan's kindergarten teacher",
        "personality": "Caring, patient, responsible, and sometimes frustrated",
    },
]


SCHOOL_ACTIVITIES = [
    {
        "activity_date": "2024-04-08",
        "activity": "Class Introduction",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and classmates",
        "outcome": "Shinchan introduced himself in his usual playful manner",
    },
    {
        "activity_date": "2024-04-15",
        "activity": "Drawing Class",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan, Kazama, Nene, Masao, Bo",
        "outcome": "Students created drawings and shared them with the class",
    },
    {
        "activity_date": "2024-04-22",
        "activity": "Outdoor Play",
        "location": "Kindergarten Playground",
        "participants": "Shinchan and classmates",
        "outcome": "The children played together during outdoor activity time",
    },
    {
        "activity_date": "2024-05-03",
        "activity": "Sports Activity",
        "location": "Kindergarten Field",
        "participants": "Shinchan and classmates",
        "outcome": "Students participated in running and team games",
    },
    {
        "activity_date": "2024-05-10",
        "activity": "Storytelling",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and classmates",
        "outcome": "Students listened to stories and discussed their favorite parts",
    },
    {
        "activity_date": "2024-05-20",
        "activity": "Art and Craft",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and classmates",
        "outcome": "Students created simple craft projects",
    },
    {
        "activity_date": "2024-06-01",
        "activity": "Classroom Cleanup",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and classmates",
        "outcome": "Students worked together to clean and organize the classroom",
    },
    {
        "activity_date": "2024-06-15",
        "activity": "Field Trip",
        "location": "Local Park",
        "participants": "Shinchan, classmates, and teachers",
        "outcome": "Students explored the park and participated in group activities",
    },
]


ADVENTURES = [
    {
        "adventure_date": "2024-01-10",
        "title": "The Missing Lunch",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and friends",
        "outcome": "Shinchan investigated a missing lunch and created considerable confusion before the mystery was resolved",
    },
    {
        "adventure_date": "2024-01-25",
        "title": "The Playground Challenge",
        "location": "Kindergarten Playground",
        "participants": "Shinchan, Kazama, Nene, Masao, Bo",
        "outcome": "The children competed in a series of playful challenges",
    },
    {
        "adventure_date": "2024-02-12",
        "title": "The Family Shopping Trip",
        "location": "Kasukabe Shopping Area",
        "participants": "Shinchan, Misae, Himawari",
        "outcome": "A simple shopping trip became chaotic because of Shinchan's behavior",
    },
    {
        "adventure_date": "2024-02-28",
        "title": "Shiro's Adventure",
        "location": "Kasukabe",
        "participants": "Shinchan and Shiro",
        "outcome": "Shinchan and Shiro went on an unexpected adventure around the neighborhood",
    },
    {
        "adventure_date": "2024-03-15",
        "title": "The School Performance",
        "location": "Futaba Kindergarten",
        "participants": "Shinchan and classmates",
        "outcome": "The class prepared for a performance while Shinchan introduced his own humorous style",
    },
    {
        "adventure_date": "2024-04-05",
        "title": "The Family Picnic",
        "location": "Local Park",
        "participants": "Nohara Family",
        "outcome": "The family enjoyed a picnic that became unexpectedly chaotic",
    },
]


# These records are used by scripts/seed_db.py.
# The script resolves character names to foreign keys when inserting
# school activities and adventures.