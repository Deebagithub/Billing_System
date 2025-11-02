# Email Configuration
EMAIL_ENABLED = True  # Set to False to disable email sending (falls back to console)

# SMTP Server Settings
EMAIL_HOST = 'smtp.gmail.com'  # Gmail SMTP server
EMAIL_PORT = 587  # Gmail uses port 587 for TLS
EMAIL_USE_TLS = True  # Use TLS encryption
EMAIL_USE_SSL = False  # Don't use SSL (we're using TLS)

# Email Account Credentials
EMAIL_HOST_USER = 'automation.mailtest01@gmail.com'  # Your email address
EMAIL_HOST_PASSWORD = 'sdpj mdae bmwa tdqj'  # Your app password (NOT your regular password)

# Email Address Settings
DEFAULT_FROM_EMAIL = 'automation.mailtest01@gmail.com'  # From address (usually same as EMAIL_HOST_USER)
EMAIL_SUBJECT_PREFIX = '[Billing System] '  # Prefix for email subjects


