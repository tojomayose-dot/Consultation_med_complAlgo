import sys
import psycopg
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit,  QSpinBox, QStackedWidget, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# Connexion à la base de données
def get_db_connection():
    return psycopg.connect(
        host="localhost",
        dbname="consultation_med",
        user="tojo",
        password="Vito"
    )

class ConsultationApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Système de Consultation Médicale")
        self.setGeometry(100, 100, 800, 600)
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.page_accueil = self.create_page_accueil()
        self.page_consultation = self.create_page_consultation()
        self.page_resultat = self.create_page_resultat()
        
        self.stacked_widget.addWidget(self.page_accueil)
        self.stacked_widget.addWidget(self.page_consultation)
        self.stacked_widget.addWidget(self.page_resultat)
        
        # Variables pour stocker les données
        self.symptomes_patient = [0] * 7
        self.budget_patient = 0
        self.prescription = []
    
    # ACCUEIL
    def create_page_accueil(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        # Titre
        titre = QLabel("Système de Consultation Médicale")
        titre.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(titre)
        
        # Espacement
        layout.addStretch()
        
        # Description
        desc = QLabel("Bienvenue dans le système de consultation.\n"
                     "Entrez les symptômes du patient et son budget\n"
                     "pour obtenir une prescription optimale.")
        desc.setFont(QFont("Arial", 12))
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)
        
        layout.addStretch()
        
        btn_commencer = QPushButton("Nouvelle Consultation")
        btn_commencer.setFont(QFont("Arial", 14))
        btn_commencer.setMinimumHeight(50)
        btn_commencer.clicked.connect(self.aller_consultation)
        layout.addWidget(btn_commencer)
        
        layout.addStretch()
        
        page.setLayout(layout)
        return page
    
    # CONSULTATION
    def create_page_consultation(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        titre = QLabel("Consultation Patient")
        titre.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(titre)
        
        layout.addWidget(QLabel("\nNom du patient:"))
        self.input_nom = QLineEdit()
        self.input_nom.setPlaceholderText("Entrez le nom...")
        layout.addWidget(self.input_nom)
        
        layout.addWidget(QLabel("\nBudget disponible (Ar):"))
        self.input_budget = QSpinBox()
        self.input_budget.setRange(0, 1000000)
        self.input_budget.setValue(50000)
        self.input_budget.setSuffix(" Ar")
        layout.addWidget(self.input_budget)
        
        # Symptômes
        layout.addWidget(QLabel("\nÉtat des symptômes (-2: très malade, 0: normal, +2: très bien):"))
        
        symptomes_noms = ["Fièvre", "Toux", "Maux de tête", "Fatigue", 
                          "Nausée", "Douleur abdominale", "Éruption cutanée"]
        
        self.inputs_symptomes = []
        
        for i, nom in enumerate(symptomes_noms):
            h_layout = QHBoxLayout()
            
            label = QLabel(f"{i+1}. {nom}:")
            label.setMinimumWidth(200)
            h_layout.addWidget(label)
            
            spinbox = QSpinBox()
            spinbox.setRange(-2, 2)
            spinbox.setValue(0)
            spinbox.setMinimumWidth(80)
            self.inputs_symptomes.append(spinbox)
            h_layout.addWidget(spinbox)
            
            h_layout.addStretch()
            layout.addLayout(h_layout)
        
        layout.addStretch()
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        btn_retour = QPushButton("Retour")
        btn_retour.clicked.connect(self.aller_accueil)
        btn_layout.addWidget(btn_retour)
        
        btn_analyser = QPushButton("Analyser et Prescrire")
        btn_analyser.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        btn_analyser.clicked.connect(self.analyser_patient)
        btn_layout.addWidget(btn_analyser)
        
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    # RÉSULTAT
    def create_page_resultat(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        titre = QLabel("Résultat de la Consultation")
        titre.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(titre)
        
        # Zone de résultat
        self.label_resultat = QLabel()
        self.label_resultat.setFont(QFont("Arial", 11))
        self.label_resultat.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.label_resultat.setWordWrap(True)
        layout.addWidget(self.label_resultat)
        
        layout.addStretch()
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        btn_accueil = QPushButton("Retour à l'accueil")
        btn_accueil.clicked.connect(self.aller_accueil)
        btn_layout.addWidget(btn_accueil)
        
        btn_nouvelle = QPushButton("Nouvelle Consultation")
        btn_nouvelle.clicked.connect(self.aller_consultation)
        btn_layout.addWidget(btn_nouvelle)
        
        layout.addLayout(btn_layout)
        
        page.setLayout(layout)
        return page
    
    # NAVIGATION
    def aller_accueil(self):
        self.stacked_widget.setCurrentIndex(0)
    
    def aller_consultation(self):
        # Réinitialiser les champs
        self.input_nom.setText("")
        self.input_budget.setValue(50)
        for spinbox in self.inputs_symptomes:
            spinbox.setValue(0)
        self.stacked_widget.setCurrentIndex(1)
    
    def aller_resultat(self):
        self.stacked_widget.setCurrentIndex(2)
    
    # ALGORITHME PRINCIPAL
    def analyser_patient(self):
        # Récupérer les données
        nom = self.input_nom.text()
        if not nom:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer le nom du patient.")
            return
        
        self.budget_patient = self.input_budget.value()
        
        for i in range(7):
            self.symptomes_patient[i] = self.inputs_symptomes[i].value()
        
        # Identifier les symptômes négatifs
        symptomes_malades = []
        for i in range(7):
            if self.symptomes_patient[i] < 0:
                symptomes_malades.append({
                    'position': i + 1,
                    'gravite': self.symptomes_patient[i]
                })
        
        # Trier par gravité (tri manuel - du plus grave au moins grave) tri a bulle angamba ty
        for i in range(len(symptomes_malades)):
            for j in range(i + 1, len(symptomes_malades)):
                if symptomes_malades[i]['gravite'] > symptomes_malades[j]['gravite']:
                    temp = symptomes_malades[i]
                    symptomes_malades[i] = symptomes_malades[j]
                    symptomes_malades[j] = temp
        
        # Récupérer les médicaments de la base de données
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nom, prix, symptome_id, efficacite FROM medicaments ORDER BY prix")
            medicaments = cursor.fetchall()
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Erreur DB", f"Erreur de connexion: {str(e)}")
            return
        
        # Sélectionner les médicaments
        self.prescription = []
        budget_restant = self.budget_patient
        
        for symptome_malade in symptomes_malades:
            symptome_pos = symptome_malade['position']
            
            for medoc in medicaments:
                medoc_nom = medoc[1]
                medoc_prix = float(medoc[2])
                medoc_symptome_id = medoc[3]
                medoc_efficacite = medoc[4]
                
                if medoc_symptome_id == symptome_pos and medoc_prix <= budget_restant:
                    self.prescription.append({
                        'nom': medoc_nom,
                        'prix': medoc_prix,
                        'symptome': symptome_pos,
                        'efficacite': medoc_efficacite
                    })
                    budget_restant = budget_restant - medoc_prix
                    break
        
        # Afficher le résultat
        self.afficher_resultat(nom)
        self.aller_resultat()
    
    def afficher_resultat(self, nom_patient):
        resultat_text = f"<h2>Patient: {nom_patient}</h2>"
        resultat_text += f"<p><b>Budget disponible:</b> {self.budget_patient}€</p>"
        resultat_text += f"<p><b>État des symptômes:</b> {self.symptomes_patient}</p>"
        resultat_text += "<hr>"
        
        if len(self.prescription) == 0:
            resultat_text += "<h3 style='color: red;'> Budget insuffisant pour traiter les symptômes.</h3>"
        else:
            resultat_text += "<h3 style='color: green;'> Prescription recommandée:</h3>"
            resultat_text += "<ul>"
            
            cout_total = 0
            for medoc in self.prescription:
                resultat_text += f"<li><b>{medoc['nom']}</b> pour symptôme {medoc['symptome']} "
                resultat_text += f"→ {medoc['prix']}€ (efficacité: +{medoc['efficacite']})</li>"
                cout_total += medoc['prix']
            
            resultat_text += "</ul>"
            resultat_text += f"<p><b>Coût total:</b> {cout_total}€</p>"
            resultat_text += f"<p><b>Budget restant:</b> {self.budget_patient - cout_total}€</p>"
        
        self.label_resultat.setText(resultat_text)

# Lancer l'application
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = ConsultationApp()
    window.show()
    sys.exit(app.exec())