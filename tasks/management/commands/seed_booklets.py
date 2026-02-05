from django.core.management.base import BaseCommand
from tasks.models import TriviaBooklet, BookletQuestion


class Command(BaseCommand):
    help = 'Seed database with sample trivia booklets and questions'

    def handle(self, *args, **options):
        # Clear existing data
        BookletQuestion.objects.all().delete()
        TriviaBooklet.objects.all().delete()
        
        # Create Booklet 1: General Knowledge
        booklet1, _ = TriviaBooklet.objects.get_or_create(
            name='General Knowledge',
            description='Test your knowledge on various topics',
            total_reward=15.00,
            active=True
        )
        
        questions1 = [
            {
                'question': 'What is the capital of France?',
                'option_a': 'London',
                'option_b': 'Paris',
                'option_c': 'Berlin',
                'correct_answer': 'B'
            },
            {
                'question': 'Which planet is known as the Red Planet?',
                'option_a': 'Venus',
                'option_b': 'Jupiter',
                'option_c': 'Mars',
                'correct_answer': 'C'
            },
            {
                'question': 'Who wrote "Romeo and Juliet"?',
                'option_a': 'Mark Twain',
                'option_b': 'William Shakespeare',
                'option_c': 'Jane Austen',
                'correct_answer': 'B'
            },
            {
                'question': 'What is the largest ocean on Earth?',
                'option_a': 'Atlantic Ocean',
                'option_b': 'Indian Ocean',
                'option_c': 'Pacific Ocean',
                'correct_answer': 'C'
            },
            {
                'question': 'In which year did World War II end?',
                'option_a': '1943',
                'option_b': '1944',
                'option_c': '1945',
                'correct_answer': 'C'
            },
            {
                'question': 'What is the smallest prime number?',
                'option_a': '0',
                'option_b': '1',
                'option_c': '2',
                'correct_answer': 'C'
            },
            {
                'question': 'Which element has the chemical symbol "Au"?',
                'option_a': 'Silver',
                'option_b': 'Gold',
                'option_c': 'Aluminum',
                'correct_answer': 'B'
            },
            {
                'question': 'What is the capital of Japan?',
                'option_a': 'Tokyo',
                'option_b': 'Osaka',
                'option_c': 'Kyoto',
                'correct_answer': 'A'
            },
            {
                'question': 'How many continents are there?',
                'option_a': '5',
                'option_b': '6',
                'option_c': '7',
                'correct_answer': 'C'
            },
            {
                'question': 'What is the speed of light?',
                'option_a': '300,000 km/s',
                'option_b': '150,000 km/s',
                'option_c': '500,000 km/s',
                'correct_answer': 'A'
            }
        ]
        
        for order, q_data in enumerate(questions1, 1):
            BookletQuestion.objects.create(
                booklet=booklet1,
                question=q_data['question'],
                option_a=q_data['option_a'],
                option_b=q_data['option_b'],
                option_c=q_data['option_c'],
                correct_answer=q_data['correct_answer'],
                order=order
            )
        
        # Create Booklet 2: Technology
        booklet2, _ = TriviaBooklet.objects.get_or_create(
            name='Technology & Computers',
            description='Test your tech knowledge',
            total_reward=12.00,
            active=True
        )
        
        questions2 = [
            {
                'question': 'Who is considered the father of computers?',
                'option_a': 'Alan Turing',
                'option_b': 'Charles Babbage',
                'option_c': 'Steve Jobs',
                'correct_answer': 'B'
            },
            {
                'question': 'What does "HTTP" stand for?',
                'option_a': 'HyperText Transfer Protocol',
                'option_b': 'High Tech Transfer Process',
                'option_c': 'Home Transfer Text Protocol',
                'correct_answer': 'A'
            },
            {
                'question': 'In what year was the first iPhone released?',
                'option_a': '2005',
                'option_b': '2007',
                'option_c': '2009',
                'correct_answer': 'B'
            },
            {
                'question': 'Which company created the Java programming language?',
                'option_a': 'Microsoft',
                'option_b': 'Oracle',
                'option_c': 'Sun Microsystems',
                'correct_answer': 'C'
            },
            {
                'question': 'What is the main function of a CPU?',
                'option_a': 'Store data',
                'option_b': 'Execute instructions',
                'option_c': 'Display graphics',
                'correct_answer': 'B'
            },
            {
                'question': 'How many bits are in a byte?',
                'option_a': '4',
                'option_b': '8',
                'option_c': '16',
                'correct_answer': 'B'
            },
            {
                'question': 'What does "AI" stand for?',
                'option_a': 'Automated Intelligence',
                'option_b': 'Artificial Intelligence',
                'option_c': 'Applied Integration',
                'correct_answer': 'B'
            },
            {
                'question': 'Which cloud provider is owned by Amazon?',
                'option_a': 'Azure',
                'option_b': 'Google Cloud',
                'option_c': 'AWS',
                'correct_answer': 'C'
            },
            {
                'question': 'What does "GPU" stand for?',
                'option_a': 'Graphics Processing Unit',
                'option_b': 'General Purpose Utility',
                'option_c': 'Global Processor Unit',
                'correct_answer': 'A'
            },
            {
                'question': 'Who invented the World Wide Web?',
                'option_a': 'Steve Jobs',
                'option_b': 'Tim Berners-Lee',
                'option_c': 'Bill Gates',
                'correct_answer': 'B'
            },
            {
                'question': 'What is the most widely used programming language?',
                'option_a': 'Java',
                'option_b': 'Python',
                'option_c': 'JavaScript',
                'correct_answer': 'C'
            },
            {
                'question': 'What is blockchain primarily known for?',
                'option_a': 'Creating viruses',
                'option_b': 'Cryptocurrency and secure transactions',
                'option_c': 'Video games',
                'correct_answer': 'B'
            }
        ]
        
        for order, q_data in enumerate(questions2, 1):
            BookletQuestion.objects.create(
                booklet=booklet2,
                question=q_data['question'],
                option_a=q_data['option_a'],
                option_b=q_data['option_b'],
                option_c=q_data['option_c'],
                correct_answer=q_data['correct_answer'],
                order=order
            )
        
        # Create Booklet 3: Science
        booklet3, _ = TriviaBooklet.objects.get_or_create(
            name='Science & Nature',
            description='Explore the wonders of science',
            total_reward=18.00,
            active=True
        )
        
        questions3 = [
            {
                'question': 'What is the chemical symbol for gold?',
                'option_a': 'Go',
                'option_b': 'Gd',
                'option_c': 'Au',
                'correct_answer': 'C'
            },
            {
                'question': 'What is the powerhouse of the cell?',
                'option_a': 'Nucleus',
                'option_b': 'Mitochondria',
                'option_c': 'Ribosome',
                'correct_answer': 'B'
            },
            {
                'question': 'How many bones do adult humans have?',
                'option_a': '186',
                'option_b': '206',
                'option_c': '226',
                'correct_answer': 'B'
            },
            {
                'question': 'What gas do plants absorb from the atmosphere?',
                'option_a': 'Oxygen',
                'option_b': 'Carbon Dioxide',
                'option_c': 'Nitrogen',
                'correct_answer': 'B'
            },
            {
                'question': 'What is the freezing point of water in Celsius?',
                'option_a': '-100°C',
                'option_b': '0°C',
                'option_c': '100°C',
                'correct_answer': 'B'
            }
        ]
        
        for order, q_data in enumerate(questions3, 1):
            BookletQuestion.objects.create(
                booklet=booklet3,
                question=q_data['question'],
                option_a=q_data['option_a'],
                option_b=q_data['option_b'],
                option_c=q_data['option_c'],
                correct_answer=q_data['correct_answer'],
                order=order
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {TriviaBooklet.objects.count()} booklets '
                f'with {BookletQuestion.objects.count()} total questions'
            )
        )
