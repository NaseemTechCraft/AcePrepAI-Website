# AcePrep-AI

## 🌐 Overview
AcePrep-AI is an intelligent interview preparation platform powered by AI. It helps users practice mock interviews, solve MCQs, and track their performance with detailed analytics and career guidance.

## 🎯 Purpose
Preparing for interviews can be challenging. AcePrep-AI solves this by providing:
- AI-powered mock interviews with realistic scenarios
- MCQ practice from various domains
- Performance tracking and analytics
- Career guidance and improvement suggestions
- Admin dashboard for content management

## ✨ Features
- **Mock Interviews**: Practice real-world interview scenarios with AI assistance
- **MCQ Practice**: Solve multiple-choice questions from diverse domains
- **Performance Analytics**: Track your progress with detailed reports and statistics
- **User Dashboard**: Personalized learning experience with progress tracking
- **Admin Panel**: Manage users, questions, and interview content
- **Career Guidance**: Get recommendations based on performance
- **User Authentication**: Secure login and registration system
- **Interview Results**: Detailed feedback and analysis of mock interviews

## 🛠️ Technologies Used
- **Frontend**: HTML5, CSS3, JavaScript
- **Backend**: Python Flask
- **Database**: SQLite/SQL
- **Datasets**: CSV, JSON
- **Hosting**: (To be specified)

## 📂 Project Structure
```text
AcePrep-AI/
│
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
│
├── datasets/
│   ├── full_interview_questions_dataset.csv
│   ├── Mock_interview_questions.json
│   └── Software Questions.csv
│
├── models/                         # ML/AI models (if any)
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
│
├── templates/
│   ├── index.html
│   ├── register.html
│   ├── login.html
│   ├── dashboard.html
│   ├── interview.html
│   ├── interview_results.html
│   ├── mcqs.html
│   ├── mcq_results.html
│   ├── performance.html
│   ├── career.html
│   ├── edit_user.html
│   ├── admin_login.html
│   └── admin_dashboard.html
│
├── uploads/                        # User-uploaded files
├── docs/
│   ├── AcePrep AI_Report.pdf          # Project report document
│   └── AcePrep AI_PPT.pptx            # Project presentation
│
└── README.md
```

## � Project Files
- [AcePrep AI Report (PDF)](docs/AcePrep%20AI_Report.pdf)
- [AcePrep AI Presentation (PPTX)](docs/AcePrep%20AI_PPT.pptx) — available in PPTX format; you can export or save it as PDF if needed.

## �🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Steps
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/AcePrep-AI.git
   cd AcePrep-AI
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   - Create a `.env` file in the project root
   - Add necessary API keys and configurations (see Configuration section)

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   - Open your browser and navigate to `http://localhost:5000`

## ⚙️ Configuration

Create a `.env` file in the project root with the following variables:

```
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_here
API_KEY=your_api_key_here
DATABASE_URL=sqlite:///database.db
ADMIN_PASSWORD=your_admin_password
```

**Note:** Never commit `.env` file to version control. It's included in `.gitignore`.

## 📱 Responsive Design
- ✅ Desktop (1920px and above)
- ✅ Tablet (768px to 1024px)
- ✅ Mobile (320px to 767px)

## 🔒 Security Features
- **Authentication**: User login and registration with password hashing
- **Authorization**: Role-based access control (User/Admin)
- **Data Validation**: Input validation on both frontend and backend
- **Secure API Calls**: HTTPS-ready configuration
- **Session Management**: Secure session handling

## 📈 Performance Optimizations
- Lazy Loading: Images and content loaded on demand
- Image Optimization: Compressed and optimized images
- Caching: Browser caching enabled for static assets
- Code Splitting: Modular JavaScript components
- Database Indexing: Optimized queries

## 🌍 Browser Support
- ✅ Chrome (Latest)
- ✅ Firefox (Latest)
- ✅ Edge (Latest)
- ✅ Safari (Latest)

## 📸 Screenshots
[Screenshots will be added here]

## 🔗 Live Demo
[Demo Code on Google Drive](https://drive.google.com/file/d/1hMwyfwHAJkkEn_CKirNJ5km5rM3uDXRJ/view?usp=drivesdk)

## 📋 Future Improvements
- Integration with popular interview platforms
- AI-powered answer evaluation
- Real-time feedback during interviews
- Video interview practice
- Peer-to-peer mock interview sessions
- Mobile app development (iOS/Android)
- Advanced analytics and reporting

## 🤝 Contributing
Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

---

# 👨‍💻 Developer Information

**Developed By:** M Naseem Hayyat  
Supervisor: Mr Faisal Hafeez  
Department of Information Technology
University of Layyah  
📧 Email: naseem.hayyat23@mail.com  
📞 Contact: +92 303 2590618

### Connect With Me
- GitHub: [github.com/naseemhayyat](https://github.com)
- Facebook: [facebook.com/naseem.hayyat](https://facebook.com)
- LinkedIn: [linkedin.com/in/naseem-hayyat](https://linkedin.com)

---

*Last Updated: June 2026*
