import torch
import numpy as np
from transformers import BertTokenizer, BertForSequenceClassification
import warnings
warnings.filterwarnings('ignore')

class ASAGPredictor:
    def __init__(self, model_path='best_asag_model.pt'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        # Load model and tokenizer
        self.model_name = 'bert-base-uncased'
        self.tokenizer = BertTokenizer.from_pretrained(self.model_name)
        
        # Initialize model
        self.model = BertForSequenceClassification.from_pretrained(
            self.model_name,
            num_labels=1
        )
        
        # Load trained weights
        checkpoint = torch.load(model_path, map_location=self.device, weights_only=False)
        
        # Handle different checkpoint formats
        if 'model_state_dict' in checkpoint:
            self.model.load_state_dict(checkpoint['model_state_dict'])
        else:
            self.model.load_state_dict(checkpoint)
            
        self.model.to(self.device)
        self.model.eval()
        print("Model loaded successfully!")
    
    def get_grade_info(self, score):
        """Convert numerical score to letter grade"""
        if score >= 0.9:
            return 'A', "Excellent"
        elif score >= 0.8:
            return 'B', "Good"
        elif score >= 0.7:
            return 'C', "Satisfactory"
        elif score >= 0.6:
            return 'D', "Needs Improvement"
        else:
            return 'F', "Insufficient"
    
    def predict(self, question, reference_answer, student_answer):
        """Predict score for a student answer"""
        # Combine texts in the format used during training
        text = f"question: {question} reference answer: {reference_answer} student answer: {student_answer}"
        
        # Tokenize
        encoding = self.tokenizer(
            text,
            truncation=True,
            padding='max_length',
            max_length=256,
            return_tensors='pt'
        )
        
        # Move to device
        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)
        
        # Predict
        with torch.no_grad():
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
            score = outputs.logits.squeeze().cpu().numpy()
        
        # Clip score to [0, 1] range
        score = np.clip(score, 0, 1)
        score = float(score)
        
        # Get grade info
        grade_letter, grade_desc = self.get_grade_info(score)
        
        return {
            'score': round(score, 3),
            'score_percentage': round(score * 100, 1),
            'grade_letter': grade_letter,
            'grade_description': grade_desc,
            'feedback': self._generate_feedback(score, grade_desc)
        }
    
    def _generate_feedback(self, score, grade_desc):
        """Generate feedback based on score"""
        if score >= 0.9:
            return "Excellent work! Your answer demonstrates comprehensive understanding and addresses all key points perfectly."
        elif score >= 0.8:
            return "Good job! Your answer shows solid understanding with minor areas for improvement."
        elif score >= 0.7:
            return "Satisfactory attempt. Your answer covers basic concepts but could benefit from more detail and clarity."
        elif score >= 0.6:
            return "Your answer needs improvement. Focus on addressing the key points and providing more accurate information."
        else:
            return "Your answer requires significant revision. Please review the material and try again."