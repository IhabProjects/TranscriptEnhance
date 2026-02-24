export interface StudentInfo {
  student_id: string;
  major: string;
  degree: string;
  division: string;
}

export interface Course {
  code: string;
  title: string;
  grade: string;
  credit_hours: number;
  quality_points: number;
}

export interface Semester {
  term_label: string;
  courses: Course[];
  term_gpa: number;
  honors?: string;
}

export interface CumulativeData {
  total_hrs_att: number;
  total_quality_points: number;
  cumulative_gpa: number;
}

export interface TranscriptData {
  student_info: StudentInfo;
  semesters: Semester[];
  cumulative: CumulativeData;
}

export interface UploadFormData {
  transcript: File | null;
  paymentScreenshot: File | null;
  email: string;
}
