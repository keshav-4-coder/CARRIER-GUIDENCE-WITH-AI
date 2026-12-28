from django.core.management.base import BaseCommand

from mentors.models import Mentor

DEMO = [
    ('Demo Mentor, Software', 'Web development and first jobs in tech', 'Technology & Coding',
     'An example profile for trying the site. Helps students plan projects and prepare for internships.'),
    ('Demo Mentor, Data', 'Data analysis and machine learning', 'Technology & Coding',
     'An example profile for trying the site. Talks through maths, Python and picking a first dataset.'),
    ('Demo Mentor, Careers', 'CVs, interviews and choosing a field', 'Career & Skills',
     'An example profile for trying the site. Good for students who are torn between two directions.'),
    ('Demo Mentor, Study abroad', 'University applications and entrance exams', 'Academic Guidance',
     'An example profile for trying the site. Covers deadlines, documents and backup plans.'),
]


class Command(BaseCommand):
    help = 'Add example mentors, clearly marked as demos, so the site can be tried locally.'

    def handle(self, *args, **options):
        for i, (name, expertise, category, bio) in enumerate(DEMO, 1):
            Mentor.objects.update_or_create(
                email=f'demo{i}@example.com',
                defaults={'full_name': name, 'expertise': expertise, 'category': category,
                          'short_bio': bio, 'is_approved': True},
            )
        self.stdout.write(self.style.SUCCESS(f'{len(DEMO)} demo mentors are ready.'))
