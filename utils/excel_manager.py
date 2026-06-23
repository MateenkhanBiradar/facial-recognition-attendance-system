import pandas as pd
import os
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ExcelManager:
    def __init__(self, excel_dir='attendance_sheets'):
        self.excel_dir = excel_dir
        os.makedirs(excel_dir, exist_ok=True)

    def generate_excel_filename(self, session_name, date=None):
        """Generate filename for attendance sheet - session-based"""
        # Clean session name for filename (remove special characters)
        clean_session_name = "".join(c for c in session_name if c.isalnum() or c in (' ', '-', '_')).strip()
        return f"{clean_session_name}.xlsx"

    def create_new_session_sheet(self, session_name, date, all_students, present_students):
        """Create a new Excel sheet for a session with date column"""
        filename = self.generate_excel_filename(session_name)
        filepath = os.path.join(self.excel_dir, filename)

        attendance_data = []
        for student in all_students:
            roll_number = student['roll_number']
            name = student['name']
            email = student.get('email', '')
            status = 'present' if roll_number in present_students else 'absent'
            attendance_data.append({
                'Roll Number': str(roll_number),  # Ensure roll number is stored as string
                'Name': name,
                'Email': email,
                date.strftime('%Y-%m-%d'): status
            })
        df = pd.DataFrame(attendance_data)
        df.to_excel(filepath, index=False)
        logger.info(f"Created new session attendance sheet: {filepath} for session '{session_name}'")
        return filepath

    def update_session_attendance_sheet(self, session_name, date, all_students, present_students):
        """Update or create session-based attendance sheet with date column"""
        filename = self.generate_excel_filename(session_name)
        filepath = os.path.join(self.excel_dir, filename)

        if not os.path.exists(filepath):
            return self.create_new_session_sheet(session_name, date, all_students, present_students)

        try:
            df = pd.read_excel(filepath)

            # Check if date column already exists
            date_column = date.strftime('%Y-%m-%d')
            if date_column in df.columns:
                logger.warning(f"Date column {date_column} already exists in {filepath}")
                return filepath

            # Clean duplicates first to prevent compounding issues
            df_copy = df.copy()
            df_copy['Roll Number'] = df_copy['Roll Number'].astype(str)
            initial_rows = len(df_copy)

            # Remove any existing duplicates, keeping the first occurrence
            df_copy = df_copy.drop_duplicates(subset=['Roll Number'], keep='first')
            cleaned_rows = len(df_copy)

            if cleaned_rows < initial_rows:
                logger.info(f"Removed {initial_rows - cleaned_rows} duplicate rows during update")

            # Get students from cleaned Excel file
            excel_students = []
            for _, row in df_copy.iterrows():
                excel_students.append({
                    'roll_number': str(row['Roll Number']),
                    'name': row['Name'],
                    'email': row.get('Email', '')
                })

            # Get roll numbers from both Excel and database
            excel_roll_numbers = set(student['roll_number'] for student in excel_students)
            db_roll_numbers = set(str(student['roll_number']) for student in all_students)

            # Find students in database but not in Excel (newly registered students)
            new_students = db_roll_numbers - excel_roll_numbers

            # Add new students to the Excel sheet
            if new_students:
                logger.info(f"Adding {len(new_students)} new students to {filepath}: {sorted(new_students)}")

                # Get existing date columns
                existing_date_cols = [col for col in df_copy.columns if col not in ['Roll Number', 'Name', 'Email']]

                # Add new rows for new students
                new_rows = []
                for roll_number in sorted(new_students):
                    # Find student details in database
                    student_details = next((s for s in all_students if str(s['roll_number']) == roll_number), None)
                    if student_details:
                        new_row = {
                            'Roll Number': str(roll_number),
                            'Name': student_details['name'],
                            'Email': student_details.get('email', '')
                        }
                        # Fill existing date columns with 'absent' (they weren't present for past sessions)
                        for col in existing_date_cols:
                            new_row[col] = 'absent'

                        new_rows.append(new_row)

                # Add new rows to DataFrame
                if new_rows:
                    new_df = pd.DataFrame(new_rows)
                    df_copy = pd.concat([df_copy, new_df], ignore_index=True)

            # Create attendance dictionary for ALL students in the updated Excel sheet
            # (including newly added students)
            all_excel_students = []
            for _, row in df_copy.iterrows():
                all_excel_students.append({
                    'roll_number': str(row['Roll Number']),
                    'name': row['Name'],
                    'email': row.get('Email', '')
                })

            attendance_dict = {}
            for student in all_excel_students:
                roll_number = student['roll_number']
                status = 'present' if roll_number in [str(p) for p in present_students] else 'absent'
                attendance_dict[roll_number] = status

            # Add new date attendance column
            df_copy[date_column] = df_copy['Roll Number'].map(attendance_dict)

            # Save updated Excel file
            df_copy.to_excel(filepath, index=False)
            logger.info(f"Added date column '{date_column}' to session sheet: {filepath}")
            if new_students:
                logger.info(f"Added {len(new_students)} new students to the session sheet")

            return filepath

        except Exception as e:
            logger.error(f"Error updating session file {filepath}: {str(e)}")
            return None

    def clear_all_session_sheets(self):
        """Delete all session Excel sheets when all students are removed to allow fresh attendance marking"""
        if not os.path.exists(self.excel_dir):
            logger.warning(f"Excel directory {self.excel_dir} does not exist")
            return False

        deleted_count = 0

        try:
            # Get all Excel files in the directory
            excel_files = [f for f in os.listdir(self.excel_dir) if f.endswith('.xlsx')]

            for filename in excel_files:
                filepath = os.path.join(self.excel_dir, filename)

                try:
                    os.remove(filepath)
                    deleted_count += 1
                    logger.info(f"Deleted Excel sheet: {filename}")

                except Exception as e:
                    logger.error(f"Error deleting {filename}: {str(e)}")

            logger.info(f"Deleted {deleted_count} Excel sheets to prepare for new course enrollment")
            return True

        except Exception as e:
            logger.error(f"Error during Excel deletion: {str(e)}")
            return False

    def remove_students_from_all_sheets(self, roll_numbers_to_remove):
        """Remove specific students from all Excel sheets in the directory"""
        if not os.path.exists(self.excel_dir):
            logger.warning(f"Excel directory {self.excel_dir} does not exist")
            return False

        removed_from_sheets = 0
        total_removed = 0

        try:
            # Get all Excel files in the directory
            excel_files = [f for f in os.listdir(self.excel_dir) if f.endswith('.xlsx')]

            for filename in excel_files:
                filepath = os.path.join(self.excel_dir, filename)

                # Extract session name from filename (remove .xlsx extension)
                session_name = filename[:-5]  # Remove '.xlsx'

                # Remove students from this sheet
                success = self.remove_specific_students(session_name, roll_numbers_to_remove)
                if success:
                    # Check how many were actually removed by comparing before/after
                    # (This is a simplified check - in practice we'd track the count)
                    removed_from_sheets += 1
                    logger.info(f"Cleaned up students {roll_numbers_to_remove} from {filename}")

            logger.info(f"Completed cleanup: removed students from {removed_from_sheets} Excel sheets")
            return True

        except Exception as e:
            logger.error(f"Error during Excel cleanup: {str(e)}")
            return False

    def remove_specific_students(self, session_name, roll_numbers_to_remove):
        """Remove specific students from Excel sheet by roll numbers"""
        filename = self.generate_excel_filename(session_name)
        filepath = os.path.join(self.excel_dir, filename)

        if not os.path.exists(filepath):
            logger.warning(f"Excel file {filepath} does not exist")
            return False

        try:
            df = pd.read_excel(filepath)

            # Convert roll numbers to strings for consistent comparison
            df['Roll Number'] = df['Roll Number'].astype(str)

            # Normalize roll numbers to remove (handle leading zeros, etc.)
            normalized_to_remove = set()
            for roll in roll_numbers_to_remove:
                # Remove leading zeros and convert to string
                normalized_roll = str(roll).lstrip('0')
                normalized_to_remove.add(normalized_roll)
                # Also add the original format
                normalized_to_remove.add(str(roll))

            initial_rows = len(df)

            # Filter out rows where roll number (normalized) is in the removal set
            df_filtered = df[~df['Roll Number'].str.lstrip('0').isin([r.lstrip('0') for r in normalized_to_remove])]

            final_rows = len(df_filtered)
            removed_count = initial_rows - final_rows

            if removed_count > 0:
                # Save the filtered Excel file
                df_filtered.to_excel(filepath, index=False)
                logger.info(f"Removed {removed_count} entries for roll numbers {roll_numbers_to_remove} from {filepath}")
                logger.info(f"Before: {initial_rows} rows, After: {final_rows} rows")
                return True
            else:
                logger.info(f"No entries found for roll numbers {roll_numbers_to_remove} in {filepath}")
                return True

        except Exception as e:
            logger.error(f"Error removing students {roll_numbers_to_remove} from {filepath}: {str(e)}")
            return False

    def remove_duplicate_students(self, session_name):
        """Remove duplicate student entries from Excel sheet, keeping only the first occurrence"""
        filename = self.generate_excel_filename(session_name)
        filepath = os.path.join(self.excel_dir, filename)

        if not os.path.exists(filepath):
            logger.warning(f"Excel file {filepath} does not exist")
            return False

        try:
            df = pd.read_excel(filepath)

            # Convert roll numbers to string for consistent comparison
            df['Roll Number'] = df['Roll Number'].astype(str)

            initial_rows = len(df)
            initial_unique = df['Roll Number'].nunique()

            # Remove duplicates, keeping only the first occurrence of each roll number
            df_cleaned = df.drop_duplicates(subset=['Roll Number'], keep='first')

            final_rows = len(df_cleaned)
            final_unique = df_cleaned['Roll Number'].nunique()

            if final_rows < initial_rows:
                # Save the cleaned Excel file
                df_cleaned.to_excel(filepath, index=False)
                logger.info(f"Removed {initial_rows - final_rows} duplicate rows from {filepath}")
                logger.info(f"Before: {initial_rows} rows, {initial_unique} unique students")
                logger.info(f"After: {final_rows} rows, {final_unique} unique students")
                return True
            else:
                logger.info(f"No duplicate rows found in {filepath}")
                return True

        except Exception as e:
            logger.error(f"Error removing duplicates from {filepath}: {str(e)}")
            return False

    def fix_null_attendance_columns(self, session_name):
        """Fix existing null values in attendance columns by marking all students as absent"""
        filename = self.generate_excel_filename(session_name)
        filepath = os.path.join(self.excel_dir, filename)

        if not os.path.exists(filepath):
            logger.warning(f"Excel file {filepath} does not exist")
            return False

        try:
            df = pd.read_excel(filepath)

            # Ensure roll numbers are strings
            df['Roll Number'] = df['Roll Number'].astype(str)

            # Find columns with null values (excluding Roll Number, Name, Email)
            date_cols = [col for col in df.columns if col not in ['Roll Number', 'Name', 'Email']]

            fixed_count = 0
            for col in date_cols:
                null_count = df[col].isnull().sum()
                if null_count > 0:
                    # Fill null values with 'absent'
                    df[col] = df[col].fillna('absent')
                    fixed_count += 1
                    logger.info(f"Fixed {null_count} null values in column {col}")

            if fixed_count > 0:
                # Save the fixed Excel file
                df.to_excel(filepath, index=False)
                logger.info(f"Fixed null values in {fixed_count} columns of {filepath}")
                return True
            else:
                logger.info(f"No null values found in {filepath}")
                return True

        except Exception as e:
            logger.error(f"Error fixing null values in {filepath}: {str(e)}")
            return False

    def get_attendance_sheet(self, session_name, date):
        """Get attendance data from existing Excel sheet"""
        filename = self.generate_excel_filename(session_name, date)
        filepath = os.path.join(self.excel_dir, filename)

        if not os.path.exists(filepath):
            return None

        try:
            df = pd.read_excel(filepath)
            return df
        except Exception as e:
            logger.error(f"Error reading Excel file {filepath}: {str(e)}")
            return None

    def synchronize_excel_with_database(self, current_db_students):
        """
        Synchronizes all session Excel sheets with the current database student list.
        Removes any students from Excel sheets who are no longer in the database.
        Includes safety checks to prevent mass deletion and handles roll number normalization.
        """
        if not os.path.exists(self.excel_dir):
            logger.warning(f"Excel directory {self.excel_dir} does not exist for synchronization.")
            return False

        if not current_db_students:
            logger.warning("Database student list is empty or None. Skipping Excel synchronization to prevent mass deletion.")
            return False

        # Normalize database roll numbers (remove leading zeros for consistent comparison)
        normalized_db_roll_numbers = {str(s['roll_number']).lstrip('0') for s in current_db_students}

        excel_files = [f for f in os.listdir(self.excel_dir) if f.endswith('.xlsx')]
        sheets_cleaned = 0

        for filename in excel_files:
            filepath = os.path.join(self.excel_dir, filename)
            try:
                df = pd.read_excel(filepath)
                if 'Roll Number' not in df.columns:
                    logger.warning(f"Skipping {filename}: 'Roll Number' column not found.")
                    continue

                # Normalize Excel roll numbers for comparison
                df['Roll Number'] = df['Roll Number'].astype(str)
                df['Normalized Roll Number'] = df['Roll Number'].str.lstrip('0')

                # Identify students in Excel but not in the database (orphaned students)
                orphaned_students_df = df[~df['Normalized Roll Number'].isin(normalized_db_roll_numbers)]
                orphaned_roll_numbers = orphaned_students_df['Roll Number'].tolist()

                if not orphaned_students_df.empty:
                    # Safety check: Prevent mass deletion if too many students are identified as orphaned
                    if len(orphaned_students_df) > len(df) * 0.5:  # If more than 50% are orphaned
                        logger.error(f"Synchronization aborted for {filename}: Attempted to remove more than 50% of students. "
                                     f"({len(orphaned_students_df)} out of {len(df)} rows). "
                                     f"Check database and Excel integrity. Orphaned: {orphaned_roll_numbers}")
                        continue

                    df_cleaned = df[df['Normalized Roll Number'].isin(normalized_db_roll_numbers)]
                    df_cleaned = df_cleaned.drop(columns=['Normalized Roll Number']) # Remove helper column

                    # Save the cleaned Excel file
                    df_cleaned.to_excel(filepath, index=False)
                    sheets_cleaned += 1
                    logger.info(f"Removed {len(orphaned_students_df)} orphaned students "
                                f"({', '.join(orphaned_roll_numbers)}) from {filename}")
                else:
                    df = df.drop(columns=['Normalized Roll Number']) # Remove helper column
                    df.to_excel(filepath, index=False) # Resave to remove temp column
                    logger.info(f"No orphaned students found in {filename}.")

            except Exception as e:
                logger.error(f"Error synchronizing {filename}: {str(e)}")

        if sheets_cleaned > 0:
            logger.info(f"Successfully synchronized {sheets_cleaned} Excel sheets with the database.")
            return True
        else:
            logger.info("No Excel sheets required synchronization.")
            return False

    def generate_class_summary(self, session_name, date, all_students, present_students):
        """Generate a summary of attendance for the session"""
        total_students = len(all_students)
        present_count = len(present_students)
        absent_count = total_students - present_count

        summary = {
            'session_name': session_name,
            'date': date.strftime('%Y-%m-%d'),
            'total_students': total_students,
            'present_count': present_count,
            'absent_count': absent_count,
            'attendance_percentage': round((present_count / total_students) * 100, 2) if total_students > 0 else 0,
            'present_students': present_students
        }

        return summary

