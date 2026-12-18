from  TeacherTool.B2 import B2
from colorama import Fore
from docx import Document
import docxedit
import numpy as np
import os
import tempfile
from Reporter.FileGenerator import FileGenerator

class filegenerator_child(FileGenerator):

    def __init__(
        self,
        language_level=None,
        students=None,
        num_exam=None,
        list_values=None,
    ):
        self.language_level = language_level
        self.students = students
        self.num_exam = num_exam
        self.values = list_values

    @staticmethod
    def _value(values, category, student_index, default=""):
        category_values = values.get(category, []) if isinstance(values, dict) else []
        if student_index < len(category_values):
            value = category_values[student_index]
            return "" if value is None else str(value).strip()
        return default

    @staticmethod
    def _score(instance, value):
        if not value or value.upper() == "X":
            return "X"

        try:
            obtained_text, total_text = value.split("/", 1)
            obtained = float(obtained_text.strip())
            total = float(total_text.strip())
            if total <= 0 or obtained < 0 or obtained > total:
                return "X"
            return round(obtained / total * 100, 2)
        except (AttributeError, TypeError, ValueError):
            return "X"

    @staticmethod
    def _fraction(values, category, index):
        category_values = values.get(category, []) if isinstance(values, dict) else []
        if index < len(category_values):
            value = str(category_values[index]).strip() if category_values[index] is not None else ""
            return value if value and value.upper() != "X" else "X"
        return "X"

    @staticmethod
    def _overall(values, student_index, language_level):
        categories = ["Reading", "Listening", "Writing", "Speaking"]
        if language_level != "B1":
            categories.append("Use_English")

        category_percentages = []
        for category in categories:
            category_values = values.get(category, []) if isinstance(values, dict) else []
            if student_index >= len(category_values):
                continue

            value = str(category_values[student_index]).strip() if category_values[student_index] is not None else ""
            if not value or value.upper() == "X":
                continue

            try:
                obtained_text, total_text = value.split("/", 1)
                obtained = float(obtained_text.strip())
                total = float(total_text.strip())
                if total > 0 and 0 <= obtained <= total:
                    category_percentages.append(obtained / total * 100)
            except (TypeError, ValueError):
                continue

        if not category_percentages:
            return "X"
        average = sum(category_percentages) / len(category_percentages)
        return int(average + 0.5)

    def get_info(self,average_overall,average_reading,average_listening,average_speaking,average_writing,average_use_english):
            language_level, students, num_exam = self.language_level, self.students, self.num_exam

            dict_results = {
                'Name' : [],
                'Reading': [],
                'Listening': [],
                'Writing': [],
                'Speaking': [],
                'Use_English': [],
                'Overall': []             
            }

            for st in range(0,students):
                average_test = []
                name = self._value(self.values, 'Name', int(st), f"Alumno {int(st) + 1}")
                dict_results['Name'].append(name or f"Alumno {int(st) + 1}")
                
                instance = B2(name,num_exam)

                category_results = {}
                for category in ('Reading', 'Listening', 'Writing', 'Speaking'):
                    value = self._value(self.values, category, st)
                    result = self._score(instance, value)
                    category_results[category] = result
                    dict_results[category].append(result)
                    if isinstance(result, (int, float)):
                        average_test.append(result)

                if language_level == "B1":
                    result = "X"
                else:
                    value = self._value(self.values, 'Use_English', st)
                    result = self._score(instance, value)
                    if isinstance(result, (int, float)):
                        average_test.append(result)
                dict_results['Use_English'].append(result)

                '''
                instance = B2(dict_results['Name'],num_exam)
                avg_reading = []
                avg_listening = []
                avg_writing = []
                avg_speaking = []
                avg_use_english = []
                for _ in range(0,num_exam):            
                    average_test = []
                    #Reading
                    aux = dict_results['Name'][students]
                    reading = instance.filter(str(aux))
                    result = instance.percent_category(int(reading[0]),int(reading[1]))
                    average_test.append(result)
                    avg_reading.append(result)
                    #Listening
                    aux = dict_results['Listening'][students]
                    listening = instance.filter(aux)
                    result = instance.percent_category(listening[0],listening[1])
                    average_test.append(result)
                    avg_listening.append(result)
                    #Writting
                    aux = dict_results['Writing'][students]
                    writing = instance.filter(aux)
                    result = instance.percent_category(writing[0],writing[1])
                    average_test.append(result)
                    avg_writing.append(result)
                    dict_results['Writing'].append(str(aux))
                    #Speaking
                    aux = dict_results['Speaking'][students]
                    speaking = instance.filter(aux)
                    result = instance.percent_category(speaking[0],speaking[1])
                    average_test.append(result)
                    avg_speaking.append(result)
                    dict_results['Speaking'].append(str(aux))
                    if (language_level[0] == "B2" and language_level[1] == 2) or (language_level[0] == "C1"):
                        #English use
                        aux = dict_results['Use_English'][students]
                        english_use = instance.filter(aux)                    
                        result = instance.percent_category(english_use[0],english_use[1])
                        average_test.append(result)
                        avg_use_english.append(result)
                        dict_results['Use_English'].append(str(aux))
                    else: #It is a B1 exam
                        dict_results['Use_English'].append(str('X'))
                    #calculate average and insert in Overall array
                    aux = np.mean(average_test)
                    dict_results['Overall'].append(np.ceil(aux))                
                average_overall.append(aux)
                
                average_reading.append(np.mean(avg_reading))
                average_listening.append(np.mean(avg_listening))
                average_writing.append(np.mean(avg_writing))
                average_speaking.append(np.mean(avg_speaking))
                if (language_level[0] == "B2" and language_level[1] == 2) or (language_level[0] == "C1"):
                    average_use_english.append(np.mean(avg_use_english))
                '''
                overall = self._overall(self.values, st, language_level)
                dict_results['Overall'].append(overall)
                
            return language_level, dict_results, num_exam, students



    def generate_files(self,dict_notes,num_exam):
        valuetoclean = "np.float64("        
        name_file = 'test.docx'
        print(dict_notes)

        template_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            name_file,
        )
        document = Document(template_file)

        fraction = lambda category, index: self._fraction(self.values, category, index)

        if num_exam == 1 and len(dict_notes['Name']) == 1:
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=0, new_string=str(dict_notes['Name']).replace('[\'','').replace('\']',''))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=1, new_string=fraction('Reading', 0))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=2, new_string="X" if self.language_level == "B1" else fraction('Use_English', 0))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=3, new_string=fraction('Writing', 0))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=4, new_string=fraction('Listening', 0))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=5, new_string=fraction('Speaking', 0))
            docxedit.add_text_in_table(document.tables[0], row_num=1, column_num=6, new_string=str(dict_notes['Overall']).replace(valuetoclean,'').replace(')','').replace('[','').replace(']',''))
        elif num_exam == 1 and len(dict_notes['Name']) > 1:
            for i in range(0,len(dict_notes['Name'])):            
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=0, new_string=str(dict_notes['Name'][i]).replace('[\'','').replace('\']',''))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=1, new_string=fraction('Reading', i))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=2, new_string="X" if self.language_level == "B1" else fraction('Use_English', i))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=3, new_string=fraction('Writing', i))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=4, new_string=fraction('Listening', i))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=5, new_string=fraction('Speaking', i))
                docxedit.add_text_in_table(document.tables[0], row_num=i+1, column_num=6, new_string=str(dict_notes['Overall'][int(i)]).replace(valuetoclean,'').replace(')','').replace('[','').replace(']',''))

        with tempfile.NamedTemporaryFile(
            prefix="test_results_",
            suffix=".docx",
            delete=False,
        ) as generated_file:
            file_newname_newfile = generated_file.name

        document.save(file_newname_newfile)
        return file_newname_newfile