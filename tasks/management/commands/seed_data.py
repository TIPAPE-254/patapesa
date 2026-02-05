from django.core.management.base import BaseCommand
from tasks.models import VideoTask, TriviaQuestion


class Command(BaseCommand):
    help = 'Seed database with initial video tasks and trivia questions'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')
        
        # Create video tasks
        videos = [
            {
                'title': 'Learn Python Programming',
                'youtube_url': 'https://www.youtube.com/watch?v=_uQrJ0TkZlc',
                'min_watch_seconds': 60,
                'reward_points': 5,
                'daily_limit': 1,
            },
            {
                'title': 'Web Development Tutorial',
                'youtube_url': 'https://www.youtube.com/watch?v=UB1O30fR-EE',
                'min_watch_seconds': 45,
                'reward_points': 4,
                'daily_limit': 1,
            },
            {
                'title': 'Machine Learning Basics',
                'youtube_url': 'https://www.youtube.com/watch?v=ukzFI9rgwfU',
                'min_watch_seconds': 90,
                'reward_points': 8,
                'daily_limit': 1,
            },
            {
                'title': 'Digital Marketing Tips',
                'youtube_url': 'https://www.youtube.com/watch?v=nU-IIXBWlS4',
                'min_watch_seconds': 30,
                'reward_points': 3,
                'daily_limit': 2,
            },
            {
                'title': 'Financial Literacy 101',
                'youtube_url': 'https://www.youtube.com/watch?v=WEDIj9JBTC8',
                'min_watch_seconds': 60,
                'reward_points': 5,
                'daily_limit': 1,
            },
        ]
        
        for video_data in videos:
            video, created = VideoTask.objects.get_or_create(
                youtube_url=video_data['youtube_url'],
                defaults=video_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created video: {video.title}'))
        
        # Create trivia questions
        trivia_questions = [
            {
                'question': 'What is the capital city of Kenya?',
                'choices': ['Nairobi', 'Mombasa', 'Kisumu', 'Nakuru'],
                'correct_answer': 'Nairobi',
                'reward_points': 2,
            },
            {
                'question': 'Which year did Kenya gain independence?',
                'choices': ['1960', '1963', '1964', '1965'],
                'correct_answer': '1963',
                'reward_points': 2,
            },
            {
                'question': 'What is the currency of Kenya?',
                'choices': ['Shilling', 'Dollar', 'Pound', 'Rand'],
                'correct_answer': 'Shilling',
                'reward_points': 2,
            },
            {
                'question': 'Which is the highest mountain in Africa?',
                'choices': ['Mount Kenya', 'Mount Kilimanjaro', 'Mount Elgon', 'Mount Meru'],
                'correct_answer': 'Mount Kilimanjaro',
                'reward_points': 3,
            },
            {
                'question': 'What is M-Pesa?',
                'choices': ['A mobile money service', 'A bank', 'A restaurant', 'A shopping mall'],
                'correct_answer': 'A mobile money service',
                'reward_points': 2,
            },
            {
                'question': 'How many counties does Kenya have?',
                'choices': ['45', '47', '50', '52'],
                'correct_answer': '47',
                'reward_points': 3,
            },
            {
                'question': 'What is the official language of Kenya?',
                'choices': ['Swahili and English', 'Only English', 'Only Swahili', 'French'],
                'correct_answer': 'Swahili and English',
                'reward_points': 2,
            },
            {
                'question': 'Which ocean borders Kenya?',
                'choices': ['Indian Ocean', 'Atlantic Ocean', 'Pacific Ocean', 'Arctic Ocean'],
                'correct_answer': 'Indian Ocean',
                'reward_points': 2,
            },
            {
                'question': 'What is the largest national park in Kenya?',
                'choices': ['Tsavo National Park', 'Maasai Mara', 'Amboseli', 'Nairobi National Park'],
                'correct_answer': 'Tsavo National Park',
                'reward_points': 3,
            },
            {
                'question': 'Which Kenyan athlete is known as the fastest man?',
                'choices': ['Eliud Kipchoge', 'David Rudisha', 'Ferdinand Omanyala', 'Julius Yego'],
                'correct_answer': 'Ferdinand Omanyala',
                'reward_points': 3,
            },
            {
                'question': 'What does CPU stand for in computing?',
                'choices': ['Central Processing Unit', 'Computer Personal Unit', 'Central Program Utility', 'Computer Processing Unit'],
                'correct_answer': 'Central Processing Unit',
                'reward_points': 2,
            },
            {
                'question': 'What is the largest planet in our solar system?',
                'choices': ['Jupiter', 'Saturn', 'Earth', 'Mars'],
                'correct_answer': 'Jupiter',
                'reward_points': 2,
            },
            {
                'question': 'How many continents are there?',
                'choices': ['5', '6', '7', '8'],
                'correct_answer': '7',
                'reward_points': 2,
            },
            {
                'question': 'What is the chemical symbol for gold?',
                'choices': ['Au', 'Ag', 'Fe', 'Cu'],
                'correct_answer': 'Au',
                'reward_points': 3,
            },
            {
                'question': 'What year was Facebook founded?',
                'choices': ['2003', '2004', '2005', '2006'],
                'correct_answer': '2004',
                'reward_points': 3,
            },
        ]
        
        for trivia_data in trivia_questions:
            trivia, created = TriviaQuestion.objects.get_or_create(
                question=trivia_data['question'],
                defaults=trivia_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created trivia: {trivia.question[:50]}'))
        
        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
