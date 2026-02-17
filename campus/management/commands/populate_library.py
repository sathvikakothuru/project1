from django.core.management.base import BaseCommand
from campus.models import Book
from django.core.files import File
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import os
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
import io

class Command(BaseCommand):
    help = 'Populate library with sample B.Tech books with PDF files and cover images'

    def generate_cover_image(self, book_data, filename):
        """Generate a cover image for a book"""
        # Create media directory if it doesn't exist
        media_dir = os.path.join(settings.MEDIA_ROOT, 'book_covers')
        os.makedirs(media_dir, exist_ok=True)
        
        filepath = os.path.join(media_dir, filename)
        
        # Create image with gradient background
        width, height = 400, 600
        image = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(image)
        
        # Define color schemes for different subjects
        color_schemes = {
            'Signals and Systems': ('#1a237e', '#3949ab'),
            'Digital Electronics': ('#0d47a1', '#1976d2'),
            'Electromagnetic Theory': ('#004d40', '#00897b'),
            'Communication Systems': ('#1565c0', '#42a5f5'),
            'VLSI Design': ('#311b92', '#5e35b1'),
            'Microprocessors': ('#b71c1c', '#e53935'),
            'Control Systems': ('#e65100', '#ff6f00'),
            'Embedded Systems': ('#4a148c', '#7b1fa2'),
        }
        
        # Get colors for this subject
        subject = book_data['subject']
        if subject in color_schemes:
            color1, color2 = color_schemes[subject]
        else:
            color1, color2 = ('#1a237e', '#3949ab')
        
        # Convert hex to RGB
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        rgb1 = hex_to_rgb(color1)
        rgb2 = hex_to_rgb(color2)
        
        # Create gradient background
        for y in range(height):
            ratio = y / height
            r = int(rgb1[0] * (1 - ratio) + rgb2[0] * ratio)
            g = int(rgb1[1] * (1 - ratio) + rgb2[1] * ratio)
            b = int(rgb1[2] * (1 - ratio) + rgb2[2] * ratio)
            draw.rectangle([(0, y), (width, y + 1)], fill=(r, g, b))
        
        # Add decorative elements
        draw.rectangle([(20, 20), (380, 580)], outline='white', width=3)
        draw.rectangle([(30, 30), (370, 570)], outline='white', width=1)
        
        # Try to use a nice font, fall back to default if not available
        try:
            title_font = ImageFont.truetype("arial.ttf", 36)
            author_font = ImageFont.truetype("arial.ttf", 24)
            subject_font = ImageFont.truetype("arial.ttf", 18)
        except:
            # Use default font if custom font not available
            title_font = ImageFont.load_default()
            author_font = ImageFont.load_default()
            subject_font = ImageFont.load_default()
        
        # Add book icon/symbol at top
        draw.ellipse([(170, 60), (230, 120)], fill='white', outline='white')
        draw.text((190, 75), "📚", fill='white', font=subject_font)
        
        # Add title (wrap text if too long)
        title = book_data['title']
        title_y = 150
        
        # Simple text wrapping
        words = title.split()
        lines = []
        current_line = []
        
        for word in words:
            current_line.append(word)
            test_line = ' '.join(current_line)
            bbox = draw.textbbox((0, 0), test_line, font=title_font)
            if bbox[2] - bbox[0] > 320:  # Max width
                current_line.pop()
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Draw title lines
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=title_font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            draw.text((x, title_y), line, fill='white', font=title_font)
            title_y += 45
        
        # Add author
        author_text = f"by {book_data['author']}"
        bbox = draw.textbbox((0, 0), author_text, font=author_font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        draw.text((x, title_y + 30), author_text, fill='white', font=author_font)
        
        # Add subject at bottom
        subject_text = book_data['subject']
        bbox = draw.textbbox((0, 0), subject_text, font=subject_font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        draw.text((x, 520), subject_text, fill='white', font=subject_font)
        
        # Add "B.Tech Engineering" label
        label_text = "B.Tech Engineering"
        bbox = draw.textbbox((0, 0), label_text, font=subject_font)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        draw.text((x, 545), label_text, fill='white', font=subject_font)
        
        # Save image
        image.save(filepath, 'PNG')
        return filepath


    def generate_pdf(self, book_data, filename):
        """Generate a sample PDF for a book"""
        # Create media directory if it doesn't exist
        media_dir = os.path.join(settings.MEDIA_ROOT, 'library_books')
        os.makedirs(media_dir, exist_ok=True)
        
        filepath = os.path.join(media_dir, filename)
        
        # Create PDF
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        author_style = ParagraphStyle(
            'Author',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#424242'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        )
        
        subject_style = ParagraphStyle(
            'Subject',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#0277bd'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1976d2'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=14
        )
        
        # Title Page
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph(book_data['title'], title_style))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(f"by {book_data['author']}", author_style))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"Subject: {book_data['subject']}", subject_style))
        story.append(Spacer(1, 0.5*inch))
        
        # Description
        story.append(Paragraph("About This Book", heading_style))
        story.append(Paragraph(book_data['description'], body_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Add page break
        story.append(PageBreak())
        
        # Table of Contents
        story.append(Paragraph("Table of Contents", heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        toc_data = [
            ['Chapter', 'Title', 'Page'],
            ['1', 'Introduction', '3'],
            ['2', 'Fundamental Concepts', '15'],
            ['3', 'Advanced Topics', '45'],
            ['4', 'Practical Applications', '78'],
            ['5', 'Case Studies', '112'],
            ['6', 'Future Trends', '145'],
            ['7', 'Conclusion', '178'],
        ]
        
        toc_table = Table(toc_data, colWidths=[1*inch, 4*inch, 1*inch])
        toc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976d2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))
        
        story.append(toc_table)
        story.append(PageBreak())
        
        # Generate all 7 chapters
        chapters = [
            {
                'num': 1,
                'title': 'Introduction',
                'sections': [
                    ('Overview', f'The field of {book_data["subject"]} plays a crucial role in modern engineering and technology. This chapter provides an overview of the fundamental principles and their significance in contemporary applications. The study of {book_data["subject"]} forms the foundation for understanding advanced concepts in electronics and communication engineering.'),
                    ('Historical Development', f'The evolution of {book_data["subject"]} has been marked by significant milestones and breakthrough discoveries. From early theoretical foundations to modern practical applications, this field has continuously evolved to meet the demands of advancing technology.'),
                    ('Scope and Applications', f'{book_data["subject"]} finds applications across diverse domains including telecommunications, signal processing, control systems, and embedded systems. Understanding these applications helps students appreciate the practical relevance of theoretical concepts.'),
                    ('Learning Objectives', 'By the end of this chapter, students will be able to: understand basic concepts and terminology, identify key principles and their applications, analyze fundamental problems in the domain, and apply theoretical knowledge to practical scenarios.')
                ]
            },
            {
                'num': 2,
                'title': 'Fundamental Concepts',
                'sections': [
                    ('Basic Definitions', f'This section introduces the fundamental terminology and definitions essential for understanding {book_data["subject"]}. Clear comprehension of these basics is crucial for mastering advanced topics.'),
                    ('Mathematical Foundations', 'Mathematical tools and techniques form the backbone of analysis in this field. This section covers essential mathematical concepts including differential equations, linear algebra, and transform methods.'),
                    ('Key Principles', f'The core principles governing {book_data["subject"]} are explored in detail. These principles serve as building blocks for more complex analyses and design methodologies.'),
                    ('Worked Examples', 'Example 1: Consider a basic problem demonstrating the application of fundamental concepts. Solution: Step-by-step analysis shows how theoretical principles translate to practical problem-solving. Example 2: Another illustrative problem with detailed solution methodology.')
                ]
            },
            {
                'num': 3,
                'title': 'Advanced Topics',
                'sections': [
                    ('Complex Systems Analysis', f'Advanced analysis techniques for complex systems in {book_data["subject"]} are presented. These methods extend basic principles to handle real-world complexity and non-ideal conditions.'),
                    ('Design Methodologies', 'Systematic design approaches and optimization techniques are discussed. Students learn structured methods for developing efficient and robust solutions.'),
                    ('Performance Metrics', 'Understanding and evaluating system performance is critical. This section covers key metrics, measurement techniques, and interpretation of results.'),
                    ('Case Studies', 'Real-world case studies demonstrate the application of advanced concepts. These examples bridge the gap between theory and practice, showing how engineers solve actual problems.')
                ]
            },
            {
                'num': 4,
                'title': 'Practical Applications',
                'sections': [
                    ('Industry Applications', f'This chapter explores how {book_data["subject"]} is applied in various industries including telecommunications, automotive, aerospace, and consumer electronics.'),
                    ('Implementation Techniques', 'Practical implementation considerations including hardware constraints, software tools, and testing methodologies are covered in detail.'),
                    ('Design Examples', 'Step-by-step design examples walk through complete system development from specification to implementation and testing.'),
                    ('Laboratory Exercises', 'Hands-on laboratory exercises reinforce theoretical concepts. Students gain practical experience with industry-standard tools and equipment.')
                ]
            },
            {
                'num': 5,
                'title': 'Case Studies',
                'sections': [
                    ('Communication System Design', 'Detailed case study of a complete communication system design, including requirements analysis, architecture selection, and performance evaluation.'),
                    ('Signal Processing Application', 'Real-world signal processing application demonstrating filter design, implementation, and optimization for specific performance criteria.'),
                    ('Control System Implementation', 'Case study showing the design and implementation of a feedback control system with stability analysis and performance tuning.'),
                    ('Lessons Learned', 'Key takeaways from case studies including common pitfalls, best practices, and design trade-offs encountered in real projects.')
                ]
            },
            {
                'num': 6,
                'title': 'Future Trends',
                'sections': [
                    ('Emerging Technologies', f'Exploration of cutting-edge developments in {book_data["subject"]} including new materials, novel architectures, and innovative applications.'),
                    ('Research Directions', 'Current research frontiers and open problems in the field. Students learn about opportunities for advanced study and research contributions.'),
                    ('Industry Evolution', 'How industry trends and market demands are shaping the future of technology in this domain. Discussion of skills and knowledge areas gaining importance.'),
                    ('Sustainability and Ethics', 'Consideration of environmental impact, energy efficiency, and ethical implications of technological advancement in this field.')
                ]
            },
            {
                'num': 7,
                'title': 'Conclusion',
                'sections': [
                    ('Summary of Key Concepts', f'Comprehensive review of the main topics covered in this textbook on {book_data["subject"]}. Reinforcement of critical concepts and their interrelationships.'),
                    ('Integration of Topics', 'Discussion of how different chapters and concepts connect to form a cohesive understanding of the field. Emphasis on systems thinking and holistic approach.'),
                    ('Further Reading', 'Recommended resources for deeper study including advanced textbooks, research papers, and online resources. Guidance for continued learning beyond this course.'),
                    ('Final Remarks', 'Concluding thoughts on the importance of continuous learning and staying current with technological advancements. Encouragement for students to apply their knowledge creatively.')
                ]
            }
        ]
        
        # Generate each chapter
        for chapter in chapters:
            story.append(Paragraph(f"Chapter {chapter['num']}: {chapter['title']}", heading_style))
            story.append(Spacer(1, 0.3*inch))
            
            # Add chapter introduction
            intro = f"This chapter covers {chapter['title'].lower()} in {book_data['subject']}. The material presented here builds upon previous chapters and provides essential knowledge for understanding subsequent topics."
            story.append(Paragraph(intro, body_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Add all sections for this chapter
            for idx, (section_title, section_content) in enumerate(chapter['sections'], 1):
                story.append(Paragraph(f"{chapter['num']}.{idx} {section_title}", heading_style))
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(section_content, body_style))
                story.append(Spacer(1, 0.2*inch))
            
            # Add chapter summary
            story.append(Paragraph(f"Chapter {chapter['num']} Summary", heading_style))
            summary = f"This chapter introduced key concepts related to {chapter['title'].lower()}. Students should now be familiar with the fundamental principles, analytical techniques, and practical applications discussed. Review questions and exercises at the end of this chapter will help reinforce understanding."
            story.append(Paragraph(summary, body_style))
            story.append(Spacer(1, 0.2*inch))
            
            # Add review questions
            story.append(Paragraph("Review Questions", heading_style))
            questions = f"""
            1. Explain the main concepts introduced in this chapter on {chapter['title'].lower()}.
            2. Describe the practical applications discussed and their significance.
            3. What are the key challenges in implementing these concepts?
            4. How do the topics in this chapter relate to other areas of {book_data['subject']}?
            5. Discuss potential future developments in this area.
            """
            story.append(Paragraph(questions, body_style))
            story.append(Spacer(1, 0.3*inch))
            
            # Add page break after each chapter except the last
            if chapter['num'] < 7:
                story.append(PageBreak())
        
        # Build PDF
        doc.build(story)
        
        return filepath

    def handle(self, *args, **kwargs):
        # Sample books data
        books_data = [
            {
                'title': 'Signals and Systems',
                'author': 'Alan V. Oppenheim',
                'subject': 'Signals and Systems',
                'description': 'Comprehensive guide to signals and systems analysis, covering continuous and discrete-time signals, Fourier analysis, and system properties.',
            },
            {
                'title': 'Digital Signal Processing',
                'author': 'John G. Proakis',
                'subject': 'Signals and Systems',
                'description': 'In-depth coverage of digital signal processing fundamentals, algorithms, and applications in modern communication systems.',
            },
            {
                'title': 'Digital Electronics',
                'author': 'Morris Mano',
                'subject': 'Digital Electronics',
                'description': 'Fundamentals of digital logic design, combinational and sequential circuits, and digital system design principles.',
            },
            {
                'title': 'CMOS Digital Integrated Circuits',
                'author': 'Sung-Mo Kang',
                'subject': 'Digital Electronics',
                'description': 'Analysis and design of CMOS digital integrated circuits, covering device physics, circuit design, and layout techniques.',
            },
            {
                'title': 'Electromagnetic Field Theory',
                'author': 'Matthew Sadiku',
                'subject': 'Electromagnetic Theory',
                'description': 'Complete coverage of electromagnetic field theory, Maxwell\'s equations, and wave propagation in various media.',
            },
            {
                'title': 'Communication Systems',
                'author': 'Simon Haykin',
                'subject': 'Communication Systems',
                'description': 'Comprehensive treatment of analog and digital communication systems, modulation techniques, and information theory.',
            },
            {
                'title': 'Wireless Communications',
                'author': 'Andrea Goldsmith',
                'subject': 'Communication Systems',
                'description': 'Modern wireless communication principles, including cellular systems, MIMO, and advanced modulation schemes.',
            },
            {
                'title': 'VLSI Design',
                'author': 'Neil Weste',
                'subject': 'VLSI Design',
                'description': 'Principles of CMOS VLSI design, covering circuit design, layout, timing, and power optimization techniques.',
            },
            {
                'title': 'Microprocessor Architecture',
                'author': 'Ramesh Gaonkar',
                'subject': 'Microprocessors',
                'description': 'Detailed study of microprocessor architecture, programming, and interfacing with 8085 and 8086 processors.',
            },
            {
                'title': 'ARM System Architecture',
                'author': 'Steve Furber',
                'subject': 'Microprocessors',
                'description': 'Complete guide to ARM processor architecture, instruction set, and embedded system design.',
            },
            {
                'title': 'Modern Control Engineering',
                'author': 'Katsuhiko Ogata',
                'subject': 'Control Systems',
                'description': 'Comprehensive coverage of control system analysis and design, including classical and modern control techniques.',
            },
            {
                'title': 'Embedded Systems',
                'author': 'Raj Kamal',
                'subject': 'Embedded Systems',
                'description': 'Introduction to embedded systems design, real-time operating systems, and hardware-software co-design.',
            },
        ]
        
        # Clear existing books
        Book.objects.all().delete()
        
        count = 0
        for book_data in books_data:
            # Generate filenames
            pdf_filename = f"{book_data['title'].replace(' ', '_').lower()}.pdf"
            cover_filename = f"{book_data['title'].replace(' ', '_').lower()}_cover.png"
            
            # Generate PDF
            self.stdout.write(f"Generating PDF for: {book_data['title']}...")
            pdf_path = self.generate_pdf(book_data, pdf_filename)
            
            # Generate cover image
            self.stdout.write(f"Generating cover image for: {book_data['title']}...")
            cover_path = self.generate_cover_image(book_data, cover_filename)
            
            # Create book entry
            book = Book.objects.create(
                title=book_data['title'],
                author=book_data['author'],
                subject=book_data['subject'],
                description=book_data['description']
            )
            
            # Attach PDF file
            with open(pdf_path, 'rb') as pdf_file:
                book.pdf_file.save(pdf_filename, File(pdf_file), save=True)
            
            # Attach cover image
            with open(cover_path, 'rb') as cover_file:
                book.cover_image.save(cover_filename, File(cover_file), save=True)
            
            count += 1
            self.stdout.write(self.style.SUCCESS(f"✓ Created: {book_data['title']} (with PDF and cover)"))
        
        self.stdout.write(self.style.SUCCESS(f'\n🎉 Successfully created {count} books with PDFs and cover images!'))

