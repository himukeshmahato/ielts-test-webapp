import os;from .settings import MIDDLEWARE
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.zoho.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
EMAIL_USE_SSL = True
EMAIL_USE_TLS = False
EMAIL_TIMEOUT = 60
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'mukesh@mukeshmahato369.com.np')
SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin-allow-popups'
SUPABASE_URL = os.environ.get('SUPABASE_URL', 'https://xulcsqdgataxhtcuxkpt.supabase.co')
SUPABASE_ANON_KEY = os.environ.get('SUPABASE_ANON_KEY', 'sb_publishable_WtZJ_dy5_z8yNtuRwDAyNQ_b5EdF1Xh')
MIDDLEWARE.insert(MIDDLEWARE.index('django.contrib.auth.middleware.AuthenticationMiddleware') + 1, 'writing.sso_middleware.PortfolioSSOMiddleware')
