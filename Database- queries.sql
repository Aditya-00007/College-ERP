-- Create database
CREATE DATABASE IF NOT EXISTS college_erp;
USE college_erp;

-- DEPARTMENT table
CREATE TABLE IF NOT EXISTS Department (
  dept_id INT AUTO_INCREMENT PRIMARY KEY,
  dept_name VARCHAR(100) NOT NULL UNIQUE,
  dept_code VARCHAR(10) NOT NULL UNIQUE,
  head_of_dept INT -- References Faculty later
);

-- STUDENT table (Student can only add/update personal details)
CREATE TABLE IF NOT EXISTS Student (
  student_id INT AUTO_INCREMENT PRIMARY KEY,
  university_rollno VARCHAR(20) UNIQUE NOT NULL,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  phone VARCHAR(15),
  date_of_birth DATE,
  address TEXT,
  dept_id INT,
  admission_year YEAR,
  current_semester INT DEFAULT 1,
  cgpa DECIMAL(4,2) DEFAULT 0.00,
  profile_status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (dept_id) REFERENCES Department(dept_id) ON DELETE SET NULL
);

-- FACULTY table
CREATE TABLE IF NOT EXISTS Faculty (
  faculty_id INT AUTO_INCREMENT PRIMARY KEY,
  employee_id VARCHAR(20) UNIQUE NOT NULL,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  phone VARCHAR(15),
  dept_id INT,
  designation VARCHAR(50),
  office_room VARCHAR(20),
  joining_date DATE,
  is_active BOOLEAN DEFAULT TRUE,
  FOREIGN KEY (dept_id) REFERENCES Department(dept_id) ON DELETE SET NULL
);

-- COURSE table
CREATE TABLE IF NOT EXISTS Course (
  course_id INT AUTO_INCREMENT PRIMARY KEY,
  course_code VARCHAR(20) UNIQUE NOT NULL,
  course_name VARCHAR(100) NOT NULL,
  credits INT NOT NULL,
  dept_id INT,
  faculty_id INT,
  semester INT,
  max_students INT DEFAULT 60,
  course_type ENUM('Core', 'Elective', 'Lab', 'Project') DEFAULT 'Core',
  FOREIGN KEY (dept_id) REFERENCES Department(dept_id) ON DELETE SET NULL,
  FOREIGN KEY (faculty_id) REFERENCES Faculty(faculty_id) ON DELETE SET NULL
);

-- ENROLLMENT table
CREATE TABLE IF NOT EXISTS Enrollment (
  enroll_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  course_id INT,
  semester INT,
  academic_year YEAR,
  enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  status ENUM('Enrolled', 'Dropped', 'Completed') DEFAULT 'Enrolled',
  grade VARCHAR(2) NULL,
  grade_points DECIMAL(3,2) NULL,
  marks_obtained DECIMAL(5,2) NULL,
  total_marks DECIMAL(5,2) DEFAULT 100.00,
  FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE,
  FOREIGN KEY (course_id) REFERENCES Course(course_id) ON DELETE CASCADE,
  UNIQUE KEY unique_enrollment (student_id, course_id, semester, academic_year)
);

-- ATTENDANCE table (Only teachers can add/update)
CREATE TABLE IF NOT EXISTS Attendance (
  attendance_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  course_id INT,
  class_date DATE NOT NULL,
  status ENUM('Present', 'Absent', 'Late') DEFAULT 'Present',
  recorded_by INT NOT NULL, -- Faculty who recorded (mandatory)
  recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE,
  FOREIGN KEY (course_id) REFERENCES Course(course_id) ON DELETE CASCADE,
  FOREIGN KEY (recorded_by) REFERENCES Faculty(faculty_id) ON DELETE CASCADE,
  UNIQUE KEY unique_attendance (student_id, course_id, class_date)
);

-- TIMETABLE table (Only teachers/admin can manage)
CREATE TABLE IF NOT EXISTS Timetable (
  timetable_id INT AUTO_INCREMENT PRIMARY KEY,
  course_id INT,
  faculty_id INT,
  day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'),
  start_time TIME,
  end_time TIME,
  room_number VARCHAR(20),
  created_by INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (course_id) REFERENCES Course(course_id) ON DELETE CASCADE,
  FOREIGN KEY (faculty_id) REFERENCES Faculty(faculty_id) ON DELETE CASCADE,
  FOREIGN KEY (created_by) REFERENCES Faculty(faculty_id) ON DELETE CASCADE
);

-- FEE table (Only accounts department can update)
CREATE TABLE IF NOT EXISTS Fee (
  fee_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  semester INT,
  academic_year YEAR,
  tuition_fee DECIMAL(10,2),
  hostel_fee DECIMAL(10,2),
  misc_fee DECIMAL(10,2),
  total_amount DECIMAL(10,2),
  paid_amount DECIMAL(10,2) DEFAULT 0,
  due_date DATE,
  payment_status ENUM('Paid', 'Pending', 'Partial') DEFAULT 'Pending',
  updated_by VARCHAR(50) DEFAULT 'accounts', -- Track who updated
  last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE
);

-- STUDENT_PROFILE_APPROVAL table (Faculty approves student profiles)
CREATE TABLE IF NOT EXISTS StudentProfileApproval (
  approval_id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  faculty_id INT,
  status ENUM('Approved', 'Rejected', 'Pending') DEFAULT 'Pending',
  comments TEXT,
  reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES Student(student_id) ON DELETE CASCADE,
  FOREIGN KEY (faculty_id) REFERENCES Faculty(faculty_id) ON DELETE CASCADE
);

-- Add foreign key constraint for Department head after Faculty table is created
ALTER TABLE Department ADD CONSTRAINT fk_dept_head 
FOREIGN KEY (head_of_dept) REFERENCES Faculty(faculty_id) ON DELETE SET NULL;

-- View for Student Weekly Attendance Summary
CREATE VIEW StudentWeeklyAttendance AS
SELECT 
    a.student_id,
    a.course_id,
    c.course_name,
    WEEK(a.class_date) as week_number,
    YEAR(a.class_date) as year,
    COUNT(*) as total_classes,
    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_classes,
    ROUND((SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) / COUNT(*)) * 100, 2) as attendance_percentage
FROM Attendance a
JOIN Course c ON a.course_id = c.course_id
GROUP BY a.student_id, a.course_id, WEEK(a.class_date), YEAR(a.class_date);

-- View for Student Monthly Attendance Summary
CREATE VIEW StudentMonthlyAttendance AS
SELECT 
    a.student_id,
    a.course_id,
    c.course_name,
    MONTH(a.class_date) as month_number,
    YEAR(a.class_date) as year,
    COUNT(*) as total_classes,
    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) as present_classes,
    ROUND((SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) / COUNT(*)) * 100, 2) as attendance_percentage
FROM Attendance a
JOIN Course c ON a.course_id = c.course_id
GROUP BY a.student_id, a.course_id, MONTH(a.class_date), YEAR(a.class_date);

-- View for Student Marks and Grades
CREATE VIEW StudentMarksView AS
SELECT 
    e.student_id,
    e.course_id,
    c.course_code,
    c.course_name,
    c.credits,
    e.semester,
    e.academic_year,
    e.marks_obtained,
    e.total_marks,
    ROUND((e.marks_obtained / e.total_marks) * 100, 2) as percentage,
    e.grade,
    e.grade_points
FROM Enrollment e
JOIN Course c ON e.course_id = c.course_id
WHERE e.marks_obtained IS NOT NULL;

-- View for Student CGPA Calculation
CREATE VIEW StudentCGPA AS
SELECT 
    student_id,
    semester,
    academic_year,
    ROUND(SUM(grade_points * credits) / SUM(credits), 2) as semester_sgpa,
    (SELECT ROUND(SUM(grade_points * credits) / SUM(credits), 2) 
     FROM Enrollment e2 
     JOIN Course c2 ON e2.course_id = c2.course_id 
     WHERE e2.student_id = e.student_id AND e2.grade_points IS NOT NULL) as overall_cgpa
FROM Enrollment e
JOIN Course c ON e.course_id = c.course_id
WHERE e.grade_points IS NOT NULL
GROUP BY student_id, semester, academic_year;

-- Procedure for Faculty to add attendance
DELIMITER $$
CREATE PROCEDURE AddAttendance(
    IN p_student_id INT,
    IN p_course_id INT,
    IN p_class_date DATE,
    IN p_status ENUM('Present', 'Absent', 'Late'),
    IN p_faculty_id INT
)
BEGIN
    INSERT INTO Attendance (student_id, course_id, class_date, status, recorded_by)
    VALUES (p_student_id, p_course_id, p_class_date, p_status, p_faculty_id)
    ON DUPLICATE KEY UPDATE 
        status = VALUES(status),
        recorded_by = VALUES(recorded_by),
        recorded_at = CURRENT_TIMESTAMP;
END$$
DELIMITER ;

-- Procedure for Faculty to add marks
DELIMITER $$
CREATE PROCEDURE AddMarks(
    IN p_student_id INT,
    IN p_course_id INT,
    IN p_marks_obtained DECIMAL(5,2),
    IN p_total_marks DECIMAL(5,2),
    IN p_semester INT,
    IN p_academic_year YEAR
)
BEGIN
    UPDATE Enrollment 
    SET marks_obtained = p_marks_obtained,
        total_marks = p_total_marks,
        grade_points = CASE 
            WHEN (p_marks_obtained/p_total_marks)*100 >= 90 THEN 10.0
            WHEN (p_marks_obtained/p_total_marks)*100 >= 80 THEN 9.0
            WHEN (p_marks_obtained/p_total_marks)*100 >= 70 THEN 8.0
            WHEN (p_marks_obtained/p_total_marks)*100 >= 60 THEN 7.0
            WHEN (p_marks_obtained/p_total_marks)*100 >= 50 THEN 6.0
            WHEN (p_marks_obtained/p_total_marks)*100 >= 40 THEN 5.0
            ELSE 0.0
        END,
        grade = CASE 
            WHEN (p_marks_obtained/p_total_marks)*100 >= 90 THEN 'A+'
            WHEN (p_marks_obtained/p_total_marks)*100 >= 80 THEN 'A'
            WHEN (p_marks_obtained/p_total_marks)*100 >= 70 THEN 'B'
            WHEN (p_marks_obtained/p_total_marks)*100 >= 60 THEN 'C'
            WHEN (p_marks_obtained/p_total_marks)*100 >= 50 THEN 'D'
            WHEN (p_marks_obtained/p_total_marks)*100 >= 40 THEN 'E'
            ELSE 'F'
        END
    WHERE student_id = p_student_id 
    AND course_id = p_course_id 
    AND semester = p_semester 
    AND academic_year = p_academic_year;
END$$
DELIMITER ;

-- Procedure for Accounts to update fee
DELIMITER $$
CREATE PROCEDURE UpdateFeePayment(
    IN p_fee_id INT,
    IN p_paid_amount DECIMAL(10,2),
    IN p_payment_status ENUM('Paid', 'Pending', 'Partial')
)
BEGIN
    UPDATE Fee 
    SET paid_amount = p_paid_amount,
        payment_status = p_payment_status,
        last_updated = CURRENT_TIMESTAMP
    WHERE fee_id = p_fee_id;
END$$
DELIMITER ;

-- Procedure for Faculty to approve student profile
DELIMITER $$
CREATE PROCEDURE ApproveStudentProfile(
    IN p_student_id INT,
    IN p_faculty_id INT,
    IN p_status ENUM('Approved', 'Rejected'),
    IN p_comments TEXT
)
BEGIN
    INSERT INTO StudentProfileApproval (student_id, faculty_id, status, comments)
    VALUES (p_student_id, p_faculty_id, p_status, p_comments);
    
    UPDATE Student 
    SET profile_status = p_status 
    WHERE student_id = p_student_id;
END$$
DELIMITER ;