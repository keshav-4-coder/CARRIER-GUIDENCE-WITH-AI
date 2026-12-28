"""Roadmaps the team wrote by hand. The mentor uses them as its reference for these fields."""

CAREERS = {
    'chartered accountant': {
        'description': 'Chartered Accountant - Finance & Accounting Professional',
        'summary': 'Specialized finance professional handling accounting, taxation, and auditing with high earning potential.',
        'skills': ['Accounting', 'Taxation', 'Auditing', 'Financial Management', 'Business Law'],
        'roadmap': [
            {'step': 1, 'stage': 'CA Foundation', 'duration': '4 months', 'details': 'After 12th pass, register and study'},
            {'step': 2, 'stage': 'CA Intermediate', 'duration': '8 months', 'details': 'Two groups covering accounting, taxation, auditing'},
            {'step': 3, 'stage': 'Articleship/Internship', 'duration': '3 years', 'details': 'Practical training under practicing CA'},
            {'step': 4, 'stage': 'CA Final', 'duration': '8 months', 'details': 'Advanced topics and specializations'},
            {'step': 5, 'stage': 'Practice/Employment', 'duration': 'Ongoing', 'details': 'Own practice or company job'}
        ],
        'resources': [
            {'name': 'ICAI Official', 'url': 'https://www.icai.org', 'type': 'Registration & Study Materials'},
            {'name': 'CA Study Material', 'url': 'https://www.icai.org/post/study-material', 'type': 'Study Resources'},
            {'name': 'Online Coaching', 'url': 'https://www.unacademy.com/ca-foundation', 'type': 'Video Courses'},
            {'name': 'Practice Tests', 'url': 'https://www.testbook.com/ca', 'type': 'Mock Exams'}
        ],
        'time': '4.5 - 5.5 years total',
        'salary': '₹6-12 lakhs entry level, ₹50+ lakhs senior',
        'jobs': ['Audit Firm', 'Tax Consultant', 'Financial Advisor', 'Company Secretary', 'Own Practice']
    },
    'cybersecurity': {
        'description': 'Cybersecurity - Ethical Hacking & Network Security',
        'summary': 'Protect digital systems from attacks through ethical hacking, with excellent job prospects and high salary.',
        'skills': ['Network Security', 'Penetration Testing', 'Cryptography', 'Python', 'Linux', 'Malware Analysis'],
        'roadmap': [
            {'step': 1, 'stage': 'Networking Basics', 'duration': '1-2 months', 'details': 'TCP/IP, DNS, HTTP, OSI model'},
            {'step': 2, 'stage': 'Linux & Command Line', 'duration': '1 month', 'details': 'Operating system mastery and scripting'},
            {'step': 3, 'stage': 'Python Programming', 'duration': '2-3 months', 'details': 'Security automation and scripting'},
            {'step': 4, 'stage': 'Security Concepts', 'duration': '2 months', 'details': 'Encryption, cryptography, vulnerability analysis'},
            {'step': 5, 'stage': 'Hands-On Practice', 'duration': '2-3 months', 'details': 'HackTheBox, TryHackMe, CTF challenges'},
            {'step': 6, 'stage': 'Certifications', 'duration': '2-3 months', 'details': 'CEH, Security+, OSCP'}
        ],
        'resources': [
            {'name': 'HackTheBox', 'url': 'https://www.hackthebox.com', 'type': 'Hacking Labs'},
            {'name': 'TryHackMe', 'url': 'https://www.tryhackme.com', 'type': 'Interactive Training'},
            {'name': 'Cybrary', 'url': 'https://www.cybrary.it', 'type': 'Cybersecurity Courses'},
            {'name': 'Coursera Security+', 'url': 'https://www.coursera.org/learn/CompTIA', 'type': 'Certification Prep'}
        ],
        'time': '6-12 months to entry-level job',
        'salary': '₹5-8 lakhs entry level, ₹20-40 lakhs senior',
        'jobs': ['Security Analyst', 'Penetration Tester', 'Network Security Specialist', 'SOC Analyst', 'Security Engineer']
    },
    'business': {
        'description': 'Business Studies - Management & Entrepreneurship',
        'summary': 'Learn management, marketing, finance, and leadership to run businesses or lead organizations.',
        'skills': ['Business Management', 'Marketing', 'Finance', 'Leadership', 'Analytics', 'Strategy'],
        'roadmap': [
            {'step': 1, 'stage': 'Bachelor Degree', 'duration': '3 years', 'details': 'Business Administration or Commerce'},
            {'step': 2, 'stage': 'Internships', 'duration': '1-2 years', 'details': 'Work experience in various departments'},
            {'step': 3, 'stage': 'MBA/Specialization', 'duration': '2 years', 'details': 'Finance, Marketing, HR, or Entrepreneurship'},
            {'step': 4, 'stage': 'Management Track', 'duration': '3-5 years', 'details': 'Senior roles, director positions'},
            {'step': 5, 'stage': 'Leadership/Entrepreneurship', 'duration': 'Ongoing', 'details': 'C-suite or start own business'}
        ],
        'resources': [
            {'name': 'Coursera Business', 'url': 'https://www.coursera.org/business', 'type': 'Online Courses'},
            {'name': 'LinkedIn Learning', 'url': 'https://www.linkedin.com/learning', 'type': 'Business Skills'},
            {'name': 'Harvard ManageMentor', 'url': 'https://www.harvardbusiness.org', 'type': 'Case Studies'},
            {'name': 'Udemy Business', 'url': 'https://www.udemy.com/courses/business', 'type': 'Business Courses'}
        ],
        'time': '3-5 years for degree, 2-5 years for MBA',
        'salary': '₹3-5 lakhs entry level, ₹15-30 lakhs senior',
        'jobs': ['Business Analyst', 'Product Manager', 'Marketing Manager', 'Financial Analyst', 'Entrepreneur']
    },
    'psychology': {
        'description': 'Psychology - Mental Health & Human Behavior',
        'summary': 'Study human behavior and mental health to help people and improve quality of life.',
        'skills': ['Counseling', 'Research', 'Clinical Assessment', 'Communication', 'Ethics', 'Empathy'],
        'roadmap': [
            {'step': 1, 'stage': 'Bachelor in Psychology', 'duration': '3 years', 'details': 'Foundation in all psychology domains'},
            {'step': 2, 'stage': 'Internships/Practicum', 'duration': '1-2 years', 'details': 'Practical experience in clinics or research'},
            {'step': 3, 'stage': 'Masters Specialization', 'duration': '2 years', 'details': 'Clinical, Counseling, or Organizational Psychology'},
            {'step': 4, 'stage': 'Licensing/Certification', 'duration': '1-2 years', 'details': 'Professional credentials and registration'},
            {'step': 5, 'stage': 'Professional Practice', 'duration': 'Ongoing', 'details': 'Therapy, research, or organizational role'}
        ],
        'resources': [
            {'name': 'APA', 'url': 'https://www.apa.org', 'type': 'Psychology Association'},
            {'name': 'Coursera Psychology', 'url': 'https://www.coursera.org/learn/psychology', 'type': 'Online Courses'},
            {'name': 'University Programs', 'url': 'https://www.topuniversities.com/psychology', 'type': 'Degree Programs'},
            {'name': 'Psychology Today', 'url': 'https://www.psychologytoday.com', 'type': 'Resources & Directory'}
        ],
        'time': '3-5+ years for professional role',
        'salary': '₹2-4 lakhs entry level, ₹8-15 lakhs senior',
        'jobs': ['Clinical Psychologist', 'Counselor', 'HR Psychologist', 'Researcher', 'Life Coach']
    }
}
