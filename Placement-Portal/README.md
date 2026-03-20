# Campus Placement Management System

A comprehensive Flask-based web application for managing campus placements, student information, company records, and recruitment analytics.

## Features

- **Student Management**: Add, edit, and manage student information with CGPA tracking and department assignment
- **Company Management**: Maintain company records with minimum CGPA requirements
- **Skills Management**: Track technical skills and map them to students and companies
- **Interview Round Management**: Create and manage interview rounds for each company
- **Placement Tracking**: Record and monitor placement outcomes
- **Analytics & Reports**: View placement statistics, success rates, and departmental insights
- **Responsive Design**: Mobile-friendly interface with Bootstrap 5
- **Real-time Data**: MySQL database integration for data persistence

## Tech Stack

- **Backend**: Flask (Python 3.8+)
- **Database**: MySQL 5.7+
- **Frontend**: Jinja2 templates, Bootstrap 5, JavaScript
- **ORM**: Direct MySQL queries via mysql-connector-python

## Project Structure

```
placement_portal/
├── app.py                      # Main Flask application with all routes
├── config.py                   # Configuration and database settings
├── db.py                       # MySQL database helper
├── requirements.txt            # Python dependencies
├── templates/
│   ├── base.html              # Base template with sidebar navigation
│   ├── index.html             # Landing page
│   ├── admin_dashboard.html   # Dashboard with statistics
│   ├── students.html          # Student management list
│   ├── create_student.html    # Student creation form
│   ├── edit_student.html      # Student edit form
│   ├── companies.html         # Company management list
│   ├── create_company.html    # Company creation form
│   ├── edit_company.html      # Company edit form
│   ├── skills.html            # Skills management list
│   ├── create_skill.html      # Skill creation form
│   ├── edit_skill.html        # Skill edit form
│   ├── interview_rounds.html  # Interview rounds management
│   ├── create_interview_round.html # Interview round creation
│   ├── placements.html        # Placement results management
│   ├── create_placement.html  # Placement creation form
│   ├── reports.html           # Analytics and reports page
│   ├── 404.html               # 404 error page
│   └── 500.html               # 500 error page
├── static/
│   ├── css/
│   │   └── style.css          # Custom admin dashboard styles
│   └── js/
│       └── main.js            # Client-side JavaScript functions
└── uploads/
    └── resumes/               # Directory for resume uploads
```

## Installation

### Prerequisites

- Python 3.8 or higher
- MySQL 5.7 or higher
- pip package manager

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd placement_portal
   ```

2. **Create a virtual environment** (optional but recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database connection**
   
   Edit `config.py` and update the MySQL configuration:
   ```python
   MYSQL_CONFIG = {
       'host': 'localhost',
       'user': 'root',
       'password': 'your_password',
       'database': 'placement_system',
       'port': 3306,
   }
   ```

5. **Ensure MySQL database exists**
   
   The application expects a MySQL database named `placement_system` with the following tables:
   - `department`
   - `student`
   - `skill`
   - `company`
   - `course`
   - `student_skill`
   - `company_skill`
   - `student_course`
   - `placement_result`
   - `interview_round`
   - `interview_result`
   - `skill_test`
   - `student_test_result`
   - `internship`
   - `resume`

6. **Run the Flask application**
   ```bash
   python app.py
   ```

7. **Access the application**
   
   Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Usage

### Dashboard
- View key statistics: total students, companies, placements, and average CGPA
- See recent placement records at a glance

### Student Management
- **View All**: List all students with pagination
- **Add Student**: Create new student record with name, email, CGPA, and department
- **Edit Student**: Update existing student information
- **Delete Student**: Remove student records

### Company Management
- **View All**: List all companies
- **Add Company**: Register new company with minimum CGPA requirement
- **Edit Company**: Update company details
- **Delete Company**: Remove company records

### Skills Management
- **View All**: List all available skills
- **Add Skill**: Create new technical skill
- **Edit Skill**: Update skill information
- **Delete Skill**: Remove skill records

### Interview Rounds
- **View All**: List interview rounds by company
- **Add Round**: Create new interview round for a company
- **Delete Round**: Remove interview rounds

### Placements
- **View All**: List placement records with student and company details
- **Record Placement**: Create new placement entry with student, company, rank, and status
- **Delete Record**: Remove placement records

### Reports & Analytics
- View placement statistics and success rates
- Analyze placements per company
- Review student distribution across departments
- Export data for further analysis

## Database Schema

The application uses the following key tables:

- **department**: Department information
- **student**: Student records with CGPA and department
- **company**: Company information and CGPA requirements
- **skill**: Technical skills master data
- **student_skill**: Mapping of students to their skills
- **company_skill**: Skills required by companies
- **placement_result**: Placement outcomes
- **interview_round**: Interview structure per company

## API Endpoints

### Dashboard
- `GET /` or `/admin/dashboard` - Display admin dashboard

### Students
- `GET /admin/students` - List students
- `GET /admin/students/create` - Show student creation form
- `POST /admin/students/create` - Create new student
- `GET /admin/students/<id>/edit` - Show student edit form
- `POST /admin/students/<id>/edit` - Update student
- `POST /admin/students/<id>/delete` - Delete student

### Companies
- `GET /admin/companies` - List companies
- `GET /admin/companies/create` - Show company creation form
- `POST /admin/companies/create` - Create new company
- `GET /admin/companies/<id>/edit` - Show company edit form
- `POST /admin/companies/<id>/edit` - Update company
- `POST /admin/companies/<id>/delete` - Delete company

### Skills
- `GET /admin/skills` - List skills
- `GET /admin/skills/create` - Show skill creation form
- `POST /admin/skills/create` - Create new skill
- `GET /admin/skills/<id>/edit` - Show skill edit form
- `POST /admin/skills/<id>/edit` - Update skill
- `POST /admin/skills/<id>/delete` - Delete skill

### Interview Rounds
- `GET /admin/interview-rounds` - List interview rounds
- `GET /admin/interview-rounds/create` - Show creation form
- `POST /admin/interview-rounds/create` - Create new round
- `POST /admin/interview-rounds/<id>/delete` - Delete round

### Placements
- `GET /admin/placements` - List placements
- `GET /admin/placements/create` - Show creation form
- `POST /admin/placements/create` - Create new placement
- `POST /admin/placements/<id>/delete` - Delete placement

### Reports
- `GET /admin/reports` - View analytics and reports

## Error Handling

The application includes error handling for:
- 404 Not Found errors
- 500 Internal Server errors
- Database connection failures
- Missing required fields in forms

## Styling

The application uses:
- **Bootstrap 5**: For responsive grid and UI components
- **Bootstrap Icons**: For consistent iconography
- **Custom CSS**: Custom dashboard styling in `static/css/style.css`

### Color Scheme
- Primary: `#2c3e50` (Dark Blue-Gray)
- Secondary: `#3498db` (Light Blue)
- Accent: `#e74c3c` (Red)
- Neutral: `#ecf0f1` (Light Gray)

## Security Considerations

For production deployment:
1. Change the `SECRET_KEY` in `config.py`
2. Use environment variables for database credentials
3. Enable HTTPS/SSL
4. Implement proper authentication and authorization
5. Add input validation and sanitization
6. Use parameterized queries (already implemented)

## Troubleshooting

### Database Connection Error
- Ensure MySQL is running
- Verify database credentials in `config.py`
- Check that the `placement_system` database exists

### Port 5000 Already in Use
- Change the port in `app.py`: `app.run(port=5001)`
- Or terminate the process using port 5000

### Missing Dependencies
- Reinstall requirements: `pip install -r requirements.txt --force-reinstall`

## Performance Optimization

- Database queries include pagination for large datasets
- Indexes should be created on frequently queried columns
- Consider implementing caching for reports

## Future Enhancements

- User authentication and role-based access control
- Email notifications for placements
- Resume upload and management
- Advanced analytics with charts and graphs
- Export to PDF/Excel
- Mobile app integration
- API for third-party integrations

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please contact the development team or check the documentation.

---

**Version**: 1.0.0  
**Last Updated**: 2026-03-18
