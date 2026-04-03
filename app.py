from flask import Flask, request, jsonify
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from flask_cors import CORS   # <-- add this
from docx import Document
from flask import render_template
import PyPDF2

app = Flask(__name__)
CORS(app)
def read_docx(file):
    doc = Document(file.stream)
    text = ""
    for para in doc.paragraphs:
        text += para.text
    return text
    
def read_pdf(file):
    pdf = PyPDF2.PdfReader(file.stream)
    text = ""
    for page in pdf.pages:
        page_text= page.extract_text()
        if page_text:
            text =text + page_text
    return text
def skill_score(text):
    skills = ["python", "java", "sql", "machine learning", "data", "analysis", "c++", "html", "css"]
    
    text = text.lower()
    count = 0
    
    for skill in skills:
        if skill in text:
            count =count+ 1
    return count  
def extra_score(text):
    text = text.lower()
    score = 0

    if "project" in text:
        
        score =score+ 1
    if "experience" in text or "internship" in text:
        score = score+1
    if "college" in text or "university" in text:
        score =score+ 1
    if "@" in text:
        score =score+ 1

    return score
@app.route('/')
def home():
    return render_template('index.html')
@app.route('/analyze', methods=['POST'])
def analyze():
    
    
    
    print("Request received")
    jd = request.form['job_description']
    files = request.files.getlist('resumes')
    resumes_text = []
    
    for file in files:
        
        
        if file.filename.endswith('.docx'):
            text = read_docx(file)
        elif file.filename.endswith('.pdf'):
            text = read_pdf(file)
        else:
            
            text = ""
        resumes_text.append(text)
    
   
    documents = [jd] + [r if r.strip() != "" else "empty" for r in resumes_text]

    tfidf = TfidfVectorizer()
    matrix = tfidf.fit_transform(documents)

    scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)

    result = []

    for i, score in ranked:
        
        resume_text = resumes_text[i]
        skills_count = skill_score(resume_text)
        extra = extra_score(resume_text)

        score = score + (0.05 * extra)


        if skills_count ==0:
            
            score=0.0
            feedback = "No technical skills found"
        elif skills_count == 1:
            score = score * 0.5
            feedback = "Very few skills"
        else:
            
             
            if score > 0.6:
                
                feedback = "Highly suitable candidate"
            elif score > 0.4:
                
                feedback = "Suitable candidate"
            elif score > 0.2:
                feedback = "Partially suitable"
            else:
                feedback = "Not suitable"

        result.append({
             "Resume":files[i].filename,
             "Score": round(float(score), 2),
             "Skills Found": skills_count,
             "Extra Sections": extra,
             "Feedback": feedback
         })

    return jsonify(result)
if __name__ == "__main__":
    app.run(debug=True)
    



    

     