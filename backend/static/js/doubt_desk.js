
document.addEventListener('DOMContentLoaded', function() {
    
    const questionTextarea = document.getElementById('question');
    const charCount = document.getElementById('charCount');
    
    if (questionTextarea && charCount) {
        questionTextarea.addEventListener('input', function() {
            const length = this.value.length;
            charCount.textContent = length;
           
            if (length > 900) {
                charCount.style.color = '#f44336'; // Red
            } else if (length > 750) {
                charCount.style.color = '#ff9800'; // Orange
            } else {
                charCount.style.color = '#666'; // Gray
            }
            
            if (length > 1000) {
                this.value = this.value.substring(0, 1000);
                charCount.textContent = 1000;
            }
        });
    }
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        textarea.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
        
        textarea.style.height = 'auto';
        textarea.style.height = (textarea.scrollHeight) + 'px';
    });
    
    const facultySelect = document.getElementById('faculty_email');
    const facultyNameInput = document.getElementById('faculty_name');
    
    if (facultySelect && facultyNameInput) {
        facultySelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            if (selectedOption.value) {
                facultyNameInput.value = selectedOption.getAttribute('data-name') || '';
            }
        });
    }
    const doubtForm = document.getElementById('doubtForm');
    if (doubtForm) {
        doubtForm.addEventListener('submit', function(e) {
            const submitBtn = document.getElementById('submitBtn');
            if (submitBtn) {
                submitBtn.textContent = 'Submitting...';
                submitBtn.disabled = true;
            }

            const question = questionTextarea ? questionTextarea.value.trim() : '';
            if (question.length < 10) {
                e.preventDefault();
                alert('Please enter at least 10 characters in your question.');
                if (submitBtn) {
                    submitBtn.textContent = ' Submit Question';
                    submitBtn.disabled = false;
                }
                return false;
            }
            
            if (question.length > 1000) {
                e.preventDefault();
                alert('Question cannot exceed 1000 characters.');
                if (submitBtn) {
                    submitBtn.textContent = ' Submit Question';
                    submitBtn.disabled = false;
                }
                return false;
            }
        });
    }
    
    const replyForms = document.querySelectorAll('.reply-form');
    replyForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const btn = this.querySelector('.reply-btn');
            if (btn) {
                const originalText = btn.textContent;
                btn.textContent = 'Sending...';
                btn.disabled = true;
                
                setTimeout(() => {
                    btn.textContent = originalText;
                    btn.disabled = false;
                }, 3000);
            }
           
            const replyTextarea = this.querySelector('textarea[name="reply_text"]');
            if (replyTextarea) {
                const replyText = replyTextarea.value.trim();
                if (replyText.length < 5) {
                    e.preventDefault();
                    alert('Please enter at least 5 characters in your reply.');
                    if (btn) {
                        btn.textContent = originalText;
                        btn.disabled = false;
                    }
                    return false;
                }
            }
        });
    });
    
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('submitted') || urlParams.has('error')) {
        const formSection = document.querySelector('.ask-question-section');
        if (formSection) {
            formSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    }
    
    const doubtCards = document.querySelectorAll('.doubt-card');
    doubtCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
    
    const pendingCards = document.querySelectorAll('.doubt-card.pending');
    pendingCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(10px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0) scale(1)';
        });
    });
});

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    try {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);
        
        if (days > 0) {
            return `${days} day${days > 1 ? 's' : ''} ago`;
        } else if (hours > 0) {
            return `${hours} hour${hours > 1 ? 's' : ''} ago`;
        } else if (minutes > 0) {
            return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
        } else {
            return 'Just now';
        }
    } catch (e) {
        return dateString;
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { formatDate };
}
