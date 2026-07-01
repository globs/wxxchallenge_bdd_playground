// API Configuration
const API_CONFIG = {
    salesloft: 'http://localhost:8002',
    salesforce: 'http://localhost:8001',
    outlook: 'http://localhost:8000',
    aiProcessing: 'http://localhost:8003'
};

// Global State
let state = {
    selectedCadence: null,
    selectedTerritory: null,
    cadences: [],
    territories: [],
    contacts: [],
    currentStep: 1
};

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 IBM Bob - Campaign Contact Groom initialized');
    loadCadences();
});

// ============================================
// STEP 1: Cadence Selection
// ============================================

async function loadCadences() {
    showLoading('loading-cadences', true);
    
    try {
        const response = await fetch(`${API_CONFIG.salesloft}/v2/cadences.json?per_page=50`);
        const data = await response.json();
        
        state.cadences = data.data;
        renderCadences(state.cadences);
        
        showLoading('loading-cadences', false);
    } catch (error) {
        console.error('Error loading cadences:', error);
        showToast('Erreur lors du chargement des cadences', 'error');
        showLoading('loading-cadences', false);
    }
}

function renderCadences(cadences) {
    const container = document.getElementById('cadences-list');
    container.innerHTML = '';
    
    cadences.forEach(cadence => {
        const card = document.createElement('div');
        card.className = 'cadence-card';
        card.onclick = () => selectCadence(cadence);
        
        const priorityClass = `badge-priority-${cadence.cadence_priority}`;
        
        card.innerHTML = `
            <div class="cadence-name">${cadence.name}</div>
            <div class="cadence-meta">
                <span class="cadence-badge badge-active">${cadence.state}</span>
                <span class="cadence-badge ${priorityClass}">${cadence.cadence_priority}</span>
            </div>
            <div class="cadence-stats">
                <span>👥 ${cadence.people_count} contacts</span>
                <span>📊 ${cadence.target_daily_people}/jour</span>
            </div>
        `;
        
        container.appendChild(card);
    });
}

function selectCadence(cadence) {
    state.selectedCadence = cadence;
    
    // Update UI
    document.querySelectorAll('.cadence-card').forEach(card => {
        card.classList.remove('selected');
    });
    event.currentTarget.classList.add('selected');
    
    showToast(`Cadence sélectionnée: ${cadence.name}`, 'success');
    
    // Move to next step after a short delay
    setTimeout(() => {
        goToStep(2);
        loadTerritories();
    }, 500);
}

// ============================================
// STEP 2: Territory Selection
// ============================================

async function loadTerritories() {
    showLoading('loading-territories', true);
    
    try {
        // Load companies from local JSON file
        const response = await fetch('/data/companies.json');
        const companies = await response.json();
        
        state.territories = companies;
        renderTerritories(state.territories);
        
        // Display selected cadence info
        displaySelectedCadenceInfo();
        
        showLoading('loading-territories', false);
    } catch (error) {
        console.error('Error loading territories:', error);
        showToast('Erreur lors du chargement des territoires', 'error');
        showLoading('loading-territories', false);
    }
}

function displaySelectedCadenceInfo() {
    const container = document.getElementById('selected-cadence-info');
    container.innerHTML = `
        <div class="info-label">Cadence sélectionnée</div>
        <div class="info-value">${state.selectedCadence.name}</div>
    `;
}

function renderTerritories(territories) {
    const container = document.getElementById('territories-list');
    container.innerHTML = '';
    
    territories.forEach(territory => {
        const card = document.createElement('div');
        card.className = 'territory-card';
        card.onclick = () => selectTerritory(territory);
        
        card.innerHTML = `
            <div class="territory-name">${territory.name}</div>
            <div class="territory-domain">🌐 ${territory.domain}</div>
            <div class="territory-contacts">👥 ${territory.contact_count} contacts</div>
        `;
        
        container.appendChild(card);
    });
}

function selectTerritory(territory) {
    state.selectedTerritory = territory;
    
    showToast(`Territoire sélectionné: ${territory.name}`, 'success');
    
    // Move to next step
    setTimeout(() => {
        goToStep(3);
        loadContacts();
    }, 500);
}

// Search territories
document.getElementById('territory-search')?.addEventListener('input', (e) => {
    const searchTerm = e.target.value.toLowerCase();
    const filtered = state.territories.filter(t => 
        t.name.toLowerCase().includes(searchTerm) ||
        t.domain.toLowerCase().includes(searchTerm)
    );
    renderTerritories(filtered);
});

// ============================================
// STEP 3: Contacts Management
// ============================================

async function loadContacts() {
    showLoading('loading-contacts', true);
    
    try {
        // Query Salesforce for contacts from selected territory
        const domain = state.selectedTerritory.domain;
        const query = `SELECT Id, FirstName, LastName, Email, Title, Phone FROM Contact WHERE Email LIKE '%@${domain}'`;
        const encodedQuery = encodeURIComponent(query);
        
        const response = await fetch(`${API_CONFIG.salesforce}/services/data/v58.0/query?q=${encodedQuery}`);
        const data = await response.json();
        
        state.contacts = data.records || [];
        
        // Display selected territory info
        displaySelectedTerritoryInfo();
        
        renderContacts(state.contacts);
        
        showLoading('loading-contacts', false);
    } catch (error) {
        console.error('Error loading contacts:', error);
        showToast('Erreur lors du chargement des contacts', 'error');
        showLoading('loading-contacts', false);
    }
}

function displaySelectedTerritoryInfo() {
    const container = document.getElementById('selected-territory-info');
    container.innerHTML = `
        <div class="info-label">Territoire sélectionné</div>
        <div class="info-value">${state.selectedTerritory.name} (${state.contacts.length} contacts)</div>
        <div class="info-label" style="margin-top: 10px;">Cadence</div>
        <div class="info-value">${state.selectedCadence.name}</div>
    `;
}

function renderContacts(contacts) {
    const tbody = document.getElementById('contacts-tbody');
    tbody.innerHTML = '';
    
    if (contacts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 40px; color: #718096;">
                    Aucun contact trouvé pour ce territoire
                </td>
            </tr>
        `;
        return;
    }
    
    contacts.forEach(contact => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><input type="checkbox" class="contact-checkbox" data-id="${contact.Id}" /></td>
            <td class="contact-name">${contact.FirstName || ''} ${contact.LastName || ''}</td>
            <td class="contact-email">${contact.Email || 'N/A'}</td>
            <td>${contact.Title || 'N/A'}</td>
            <td>${contact.Phone || 'N/A'}</td>
            <td>${state.selectedTerritory.name}</td>
            <td class="contact-actions">
                <button class="btn btn-success btn-sm" onclick="checkQuality('${contact.Id}')">
                    ✓ Qualité
                </button>
                <button class="btn btn-warning btn-sm" onclick="extractOOO('${contact.Id}')">
                    📧 OOO
                </button>
                <button class="btn btn-info btn-sm" onclick="generateEmail('${contact.Id}')">
                    ✉️ Email
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Select all contacts
document.getElementById('select-all')?.addEventListener('change', (e) => {
    const checkboxes = document.querySelectorAll('.contact-checkbox');
    checkboxes.forEach(cb => cb.checked = e.target.checked);
});

// ============================================
// AI Processing Actions
// ============================================

async function checkQuality(contactId) {
    const contact = state.contacts.find(c => c.Id === contactId);
    if (!contact) return;
    
    showToast('Vérification de la qualité en cours...', 'info');
    
    try {
        const response = await fetch(`${API_CONFIG.aiProcessing}/api/check_quality`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                contact_id: contact.Id,
                email: contact.Email,
                first_name: contact.FirstName,
                last_name: contact.LastName,
                title: contact.Title,
                phone: contact.Phone,
                company: state.selectedTerritory.name
            })
        });
        
        const result = await response.json();
        displayQualityResult(result, contact);
        
    } catch (error) {
        console.error('Error checking quality:', error);
        showToast('Erreur lors de la vérification', 'error');
    }
}

function displayQualityResult(result, contact) {
    const scoreClass = result.quality_score >= 90 ? '' : result.quality_score >= 75 ? 'medium' : 'low';
    
    let issuesHtml = '';
    if (result.issues && result.issues.length > 0) {
        issuesHtml = `
            <div class="result-section">
                <div class="result-label">⚠️ Problèmes détectés</div>
                <ul class="issues-list">
                    ${result.issues.map(issue => `<li>${issue}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    let recommendationsHtml = '';
    if (result.recommendations && result.recommendations.length > 0) {
        recommendationsHtml = `
            <div class="result-section">
                <div class="result-label">💡 Recommandations</div>
                <ul class="recommendations-list">
                    ${result.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    const modalContent = `
        <h3>✓ Vérification Qualité - ${contact.FirstName} ${contact.LastName}</h3>
        
        <div class="result-section" style="text-align: center;">
            <div class="result-label">Score de Qualité</div>
            <div class="quality-score ${scoreClass}">${result.quality_score}/100</div>
            <div style="margin-top: 10px;">
                <span class="cadence-badge ${result.status === 'excellent' ? 'badge-active' : result.status === 'good' ? 'badge-priority-medium' : 'badge-priority-critical'}">
                    ${result.status === 'excellent' ? 'Excellent' : result.status === 'good' ? 'Bon' : 'Attention requise'}
                </span>
            </div>
        </div>
        
        ${issuesHtml}
        ${recommendationsHtml}
        
        <div class="result-section">
            <div class="result-label">⏱️ Temps de traitement</div>
            <div class="result-value">${result.processing_time_ms}ms</div>
        </div>
    `;
    
    showModal(modalContent);
    showToast('Vérification terminée', 'success');
}

async function extractOOO(contactId) {
    const contact = state.contacts.find(c => c.Id === contactId);
    if (!contact) return;
    
    showToast('Extraction des informations OOO...', 'info');
    
    try {
        const response = await fetch(`${API_CONFIG.aiProcessing}/api/extract_ooo`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                contact_id: contact.Id,
                email: contact.Email,
                email_content: 'Mock email content'
            })
        });
        
        const result = await response.json();
        displayOOOResult(result, contact);
        
    } catch (error) {
        console.error('Error extracting OOO:', error);
        showToast('Erreur lors de l\'extraction', 'error');
    }
}

function displayOOOResult(result, contact) {
    const oooTypeLabels = {
        'vacation': '🏖️ Congés',
        'business_trip': '✈️ Déplacement professionnel',
        'parental_leave': '👶 Congé parental',
        'sick_leave': '🏥 Arrêt maladie',
        'left_company': '🚪 A quitté l\'entreprise'
    };
    
    let alternateContactHtml = '';
    if (result.alternate_contact) {
        alternateContactHtml = `
            <div class="alternate-contact">
                <div class="result-label">👤 Contact alternatif</div>
                <div class="result-value">${result.alternate_contact.name}</div>
                <div style="margin-top: 10px;">
                    <div>📧 ${result.alternate_contact.email}</div>
                    <div>📞 ${result.alternate_contact.phone}</div>
                </div>
            </div>
        `;
    }
    
    const modalContent = `
        <h3>📧 Extraction OOO - ${contact.FirstName} ${contact.LastName}</h3>
        
        <div class="result-section">
            <div class="result-label">Type d'absence</div>
            <div class="result-value">${oooTypeLabels[result.ooo_type] || result.ooo_type}</div>
        </div>
        
        <div class="ooo-message">
            <div class="result-label">💬 Message</div>
            <div class="result-value">${result.message}</div>
        </div>
        
        ${result.return_date ? `
            <div class="result-section">
                <div class="result-label">📅 Date de retour</div>
                <div class="result-value">${new Date(result.return_date).toLocaleDateString('fr-FR')}</div>
            </div>
        ` : ''}
        
        ${alternateContactHtml}
        
        <div class="result-section">
            <div class="result-label">🎯 Confiance</div>
            <div class="result-value">${(result.confidence * 100).toFixed(1)}%</div>
        </div>
    `;
    
    showModal(modalContent);
    showToast('Extraction terminée', 'success');
}

async function generateEmail(contactId) {
    const contact = state.contacts.find(c => c.Id === contactId);
    if (!contact) return;
    
    showToast('Génération de l\'email personnalisé...', 'info');
    
    try {
        const response = await fetch(`${API_CONFIG.aiProcessing}/api/generate_email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                contact_id: contact.Id,
                first_name: contact.FirstName,
                last_name: contact.LastName,
                title: contact.Title,
                company: state.selectedTerritory.name,
                cadence_name: state.selectedCadence.name,
                context: 'Follow-up after OOO'
            })
        });
        
        const result = await response.json();
        displayEmailResult(result, contact);
        
    } catch (error) {
        console.error('Error generating email:', error);
        showToast('Erreur lors de la génération', 'error');
    }
}

function displayEmailResult(result, contact) {
    let suggestionsHtml = '';
    if (result.suggestions && result.suggestions.length > 0) {
        suggestionsHtml = `
            <div class="result-section">
                <div class="result-label">💡 Suggestions d'amélioration</div>
                <ul class="recommendations-list">
                    ${result.suggestions.map(sug => `<li>${sug}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    const modalContent = `
        <h3>✉️ Email Personnalisé - ${contact.FirstName} ${contact.LastName}</h3>
        
        <div class="email-preview">
            <div class="email-subject">
                <strong>Objet:</strong> ${result.subject}
            </div>
            <div class="email-body">${result.body}</div>
        </div>
        
        <div class="result-section">
            <div class="result-label">🎯 Score de personnalisation</div>
            <div class="result-value">${(result.personalization_score * 100).toFixed(1)}%</div>
        </div>
        
        ${suggestionsHtml}
        
        <div style="margin-top: 20px; display: flex; gap: 10px;">
            <button class="btn btn-primary" onclick="copyToClipboard(\`${result.body.replace(/`/g, '\\`')}\`)">
                📋 Copier
            </button>
            <button class="btn btn-success" onclick="sendEmail('${contact.Id}')">
                📤 Envoyer
            </button>
        </div>
    `;
    
    showModal(modalContent);
    showToast('Email généré avec succès', 'success');
}

// ============================================
// Batch Processing
// ============================================

async function batchProcess() {
    const selectedCheckboxes = document.querySelectorAll('.contact-checkbox:checked');
    
    if (selectedCheckboxes.length === 0) {
        showToast('Veuillez sélectionner au moins un contact', 'warning');
        return;
    }
    
    const contactIds = Array.from(selectedCheckboxes).map(cb => cb.dataset.id);
    const contacts = state.contacts.filter(c => contactIds.includes(c.Id));
    
    showToast(`Traitement de ${contacts.length} contacts...`, 'info');
    
    try {
        const response = await fetch(`${API_CONFIG.aiProcessing}/api/batch_process`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                contacts: contacts.map(c => ({ contact_id: c.Id, email: c.Email })),
                operation: 'check_quality'
            })
        });
        
        const result = await response.json();
        
        showToast(`✅ ${result.processed} contacts traités avec succès`, 'success');
        
    } catch (error) {
        console.error('Error in batch processing:', error);
        showToast('Erreur lors du traitement par lot', 'error');
    }
}

// ============================================
// Navigation & UI Helpers
// ============================================

function goToStep(stepNumber) {
    state.currentStep = stepNumber;
    
    // Update step indicators
    document.querySelectorAll('.step').forEach((step, index) => {
        if (index + 1 <= stepNumber) {
            step.classList.add('active');
        } else {
            step.classList.remove('active');
        }
    });
    
    // Show corresponding section
    document.querySelectorAll('.section').forEach((section, index) => {
        if (index + 1 === stepNumber) {
            section.classList.add('active');
        } else {
            section.classList.remove('active');
        }
    });
}

function goBack() {
    if (state.currentStep > 1) {
        goToStep(state.currentStep - 1);
    }
}

function showLoading(elementId, show) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = show ? 'flex' : 'none';
    }
}

function showModal(content) {
    const modal = document.getElementById('modal');
    const modalBody = document.getElementById('modal-body');
    
    modalBody.innerHTML = content;
    modal.style.display = 'block';
}

function closeModal() {
    const modal = document.getElementById('modal');
    modal.style.display = 'none';
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('modal');
    if (event.target === modal) {
        closeModal();
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <strong>${type === 'success' ? '✓' : type === 'error' ? '✗' : type === 'warning' ? '⚠' : 'ℹ'}</strong>
        ${message}
    `;
    
    container.appendChild(toast);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copié dans le presse-papier', 'success');
    }).catch(err => {
        console.error('Error copying to clipboard:', err);
        showToast('Erreur lors de la copie', 'error');
    });
}

function sendEmail(contactId) {
    showToast('Email envoyé avec succès', 'success');
    closeModal();
}

// Export for debugging
window.appState = state;
window.appConfig = API_CONFIG;

// Made with Bob
