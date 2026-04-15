import pandas as pd
import random
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker with Indian locale
fake = Faker('en_IN')

# MBTI categories mapped to professions for realism
professions_mbti = {
    'Data Analyst': ['INTJ', 'INTP', 'ISTJ'],
    'Data Scientist': ['INTJ', 'INTP', 'ISTJ'],
    'Product Manager': ['ENTJ', 'ENFJ', 'ESTJ'],
    'Team Lead': ['ENTJ', 'ENFJ', 'ESTJ'],
    'UX Designer': ['INFP', 'ENFP', 'ISFP'],
    'Frontend Developer': ['INFP', 'ENFP', 'ISFP'],
    'Backend Developer': ['INTP', 'ISTP', 'ISTJ'],
    'Machine Learning Engineer': ['INTJ', 'INTP'],
    'Marketing Specialist': ['ENFP', 'ESFP', 'ENFJ'],
    'DevOps Engineer': ['ISTJ', 'ISTP', 'INTJ'],
    'QA Tester': ['ISFJ', 'ISTJ', 'ESFJ']
}

cities = ['Bangalore', 'Mumbai', 'Delhi', 'Hyderabad', 'Pune', 'Chennai', 'Gurgaon']

# Text Templates to guarantee high-quality dataset
professional_summaries = {
    'Data Analyst': [
        "Data analyst with {years} years of experience in business analytics. Skilled in SQL, Python, and Tableau to drive data-informed decisions and strategies.",
        "Experienced reporting specialist focusing on healthcare and finance datasets. I leverage SQL and BI tools to turn complex data into actionable insights.",
        "Analytical professional with a background in transforming raw metrics into compelling narratives. Proficient in statistical analysis & identifying market trends."
    ],
    'Data Scientist': [
        "Results-oriented Data Scientist with {years} years experience building predictive models. Expert in Scikit-Learn, TensorFlow, and large-scale data processing.",
        "Passionate about applying machine learning to solve difficult business problems. Proficient in advanced statistical modeling, NLP, and deep learning architectures.",
        "Data science practitioner specializing in computer vision and time-series forecasting. Focused on deploying robust AI solutions to production environments."
    ],
    'Product Manager': [
        "Strategic Product Manager with {years} years driving product lifecycles from ideation to launch. Adept at agile methodologies and cross-functional team leadership.",
        "User-focused PM with a proven track record of increasing user engagement. I bridge the gap between engineering, product design, and business stakeholders.",
        "Experienced at defining product vision and roadmap strategies. Excel at balancing technical constraints with high-value customer requirements."
    ],
    'Team Lead': [
        "Engineering Team Lead with {years} years of experience scaling software systems. Passionate about establishing best coding practices and mentoring junior developers.",
        "Results-driven leader focusing on maximizing team velocity. Skilled in scrum management, system architecture, and delivering high-quality reliable code.",
        "Technical manager adept at aligning software engineering objectives with company goals. Strong background in microservices and cloud infrastructure."
    ],
    'UX Designer': [
        "Creative UX Designer offering {years} years of expertise in intuitive user experiences. Proficient in Figma, user research, and wireframing complex workflows.",
        "Design thinker dedicated to crafting elegant and accessible digital products. I combine aesthetic sensibilities with data-driven A/B testing methodologies.",
        "Human-computer interaction specialist focusing on responsive web design. I love transforming complicated business requirements into simple, beautiful interfaces."
    ],
    'Frontend Developer': [
        "Frontend developer skilled in React, Next.js, and modern CSS frameworks with {years} years of experience building highly interactive web applications.",
        "Passionate about pixel-perfect execution and frontend performance optimization. Experienced in creating robust component libraries and dynamic SPAs.",
        "Web developer focusing on accessibility and seamless animations. I love turning innovative UX designs into functioning, cross-browser compatible code."
    ],
    'Backend Developer': [
        "Backend systems engineer with {years} years building scalable APIs. Expert in Python, Node.js, PostgreSQL, and distributed enterprise architectures.",
        "Performance-obsessed backend developer focusing on high-throughput database design. Strong advocate for test-driven development and clean code.",
        "Server-side specialist working extensively with RESTful services, caching layers, and cloud platforms to deliver reliable software backends."
    ],
    'Machine Learning Engineer': [
        "ML Engineer with {years} years experience operationalizing AI models. Specialized in MLOPs, model monitoring, and deploying APIs on AWS/GCP.",
        "Applied machine learning engineer focusing on NLP pipeline optimization. Passionate about building robust systems capable of handling massive text datasets.",
        "Deep learning practitioner focused on scaling transformer models. Experienced in distributed training and low-latency inference optimization architectures."
    ],
    'Marketing Specialist': [
        "Digital marketing specialist bringing {years} years of expertise in SEO and growth hacking. Skilled at driving inbound metrics and brand awareness campaigns.",
        "Creative marketer focusing on social media strategy and content creation. I rely on analytics to optimize conversion funnels and user acquisition.",
        "Growth marketing manager specializing in B2B SaaS. Proven ability to scale lead generation through targeted content, webinars, and automated email campaigns."
    ],
    'DevOps Engineer': [
        "Cloud Infrastructure Engineer with {years} years focusing on CI/CD pipelines. Expert in Kubernetes, Docker, Jenkins, and automated provisioning.",
        "DevOps specialist passionate about site reliability and automation. Dedicated to reducing deployment times and improving system uptime and security.",
        "Systems administrator turned DevOps. I build secure, scalable, and highly available cloud environments utilizing Infrastructure as Code (Terraform)."
    ],
    'QA Tester': [
        "Quality Assurance engineer with {years} years creating comprehensive testing frameworks. Proficient in Selenium, Cypress, and automated API testing.",
        "Detail-oriented QA specialist focusing on manual and automated regression testing. I am dedicated to ensuring zero-defect software releases.",
        "Passionate about software reliability. I develop robust automated test suites, conduct security audits, and advocate for quality at every stage."
    ]
}

about_me_templates = {
    'analytical': [
        "I am highly logical and enjoy solving complex real-world problems. In my free time, I love playing chess, reading science fiction, and mentoring junior developers.",
        "A deep thinker who values efficiency and clear communication. I spend my weekends experimenting with new tech frameworks and contributing to open-source projects.",
        "Methodical and detail-oriented person. I strive for excellence in everything I do, whether it's optimizing a slow query or training for a half-marathon.",
        "I approach problems systematically and believe that data tells the best stories. My personal hobbies include building custom PCs, gaming, and brewing perfect coffee."
    ],
    'leadership': [
        "I thrive in collaborative environments and love leading teams to success. I am very passionate about public speaking and organizing community tech meetups.",
        "Strategic thinker with a focus on big-picture goals. I enjoy mentoring others, reading leadership books, and hosting weekly problem-solving workshops.",
        "Outgoing and energetic, I bring people together to achieve common goals. When I am not working, you can find me hiking or networking at startup events.",
        "I believe that empathy is the core of good leadership. Outside of my professional life, I volunteer at local non-profits and enjoy competitive sports."
    ],
    'creative': [
        "Passionate about design, art, and creating beautiful user experiences. I love brainstorming out-of-the-box ideas, visiting museums, and painting in my spare time.",
        "A creative soul wandering through the tech world. I enjoy listening to indie music, writing poetry, and designing intuitive interfaces for complex systems.",
        "Empathetic and imaginative, I always try to see the world from different perspectives. I am a hobbyist photographer and avid traveler exploring new cultures.",
        "Constantly seeking inspiration from nature and art. I spend my evenings attending design workshops, doing pottery, and creating digital content."
    ],
    'general': [
        "A continuous learner who is always looking for the next challenge. I enjoy collaborating with smart people to build products that make a real difference.",
        "I value a good work-life balance and believe in working smart. Outside the office, I am a foodie, an amateur chef, and a devoted dog parent.",
        "Optimistic and highly adaptable professional. I love diving into unknown territories, learning new skills on the fly, and discussing philosophy."
    ]
}

interests_pool = ['Data Analysis', 'Fitness', 'Teaching', 'Reading', 'Gaming', 'Photography', 'Music', 'Traveling', 'Cooking', 'Open-source', 'AI', 'Startups', 'Blogging', 'Investing', 'Mentoring']

def get_personality_type(mbti):
    if mbti in ['INTJ', 'INTP', 'ISTJ', 'ISTP']: return 'analytical'
    if mbti in ['ENTJ', 'ENFJ', 'ESTJ']: return 'leadership'
    if mbti in ['INFP', 'ENFP', 'ISFP', 'ESFP']: return 'creative'
    return 'general'

print("Generating 150 User Profiles...")

users_data = []
for i in range(1, 151):
    user_id = f"U{str(i).zfill(3)}"
    name = fake.name()
    age = random.randint(22, 40)
    location = random.choice(cities)
    profession = random.choice(list(professions_mbti.keys()))
    experience_years = max(1, age - 22 + random.randint(-2, 2))
    
    # Valid MBTI
    mbti = random.choice(professions_mbti[profession])
    
    # Professional Summary
    prof_template = random.choice(professional_summaries[profession])
    professional_summary = prof_template.format(years=experience_years)
    
    # About Me
    person_type = get_personality_type(mbti)
    about_me = random.choice(about_me_templates[person_type])
    
    # Interests
    num_interests = random.randint(2, 4)
    interests = ", ".join(random.sample(interests_pool, num_interests))
    
    users_data.append({
        'user_id': user_id,
        'name': name,
        'age': age,
        'location': location,
        'profession': profession,
        'experience_years': experience_years,
        'professional_summary': professional_summary,
        'about_me': about_me,
        'mbti': mbti,
        'interests': interests
    })

users_df = pd.DataFrame(users_data)
users_df.to_csv('users.csv', index=False)
print("users.csv generated successfully with 150 rows!")

print("Generating Feedback Interactions...")
feedback_data = []

# Generate interactions based on some logic to simulate real-world behavior
# Users are more likely to accept someone with the same profession or compatible MBTI
for _, viewer in users_df.iterrows():
    # Each user gets 5-10 interactions
    num_interactions = random.randint(5, 10)
    
    # Sample random users to show this viewer
    shown_users = users_df[users_df['user_id'] != viewer['user_id']].sample(n=num_interactions)
    
    for _, shown in shown_users.iterrows():
        # Baseline probability
        prob = 0.3
        
        # Increase probability if location matches
        if viewer['location'] == shown['location']:
            prob += 0.2
            
        # Increase probability if profession is similar or identical
        if viewer['profession'] == shown['profession']:
            prob += 0.4
            
        # Increase probability for compatible MBTIs (e.g., both analytical)
        if get_personality_type(viewer['mbti']) == get_personality_type(shown['mbti']):
            prob += 0.2
            
        # Cap probability
        prob = min(prob, 0.95)
        
        # Determine action
        action = 1 if random.random() < prob else 0
        
        # Timestamp
        date_offset = random.randint(1, 30)
        timestamp = (datetime.now() - timedelta(days=date_offset)).strftime('%Y-%m-%d %H:%M:%S')
        
        feedback_data.append({
            'user_id': viewer['user_id'],
            'matched_user_id': shown['user_id'],
            'action': action,
            'timestamp': timestamp
        })

feedback_df = pd.DataFrame(feedback_data)
feedback_df.to_csv('feedback.csv', index=False)
print(f"feedback.csv generated successfully with {len(feedback_df)} rows!")

print("Testing Dataset Quality Rules:")
print(f"Users Total Rows: {len(users_df)}")
print(f"Feedback Total Rows: {len(feedback_df)}")
print("Any Missing values in users? ", users_df.isnull().sum().sum() == 0)
print("Any Duplicates in users? ", users_df.duplicated().sum() == 0)
