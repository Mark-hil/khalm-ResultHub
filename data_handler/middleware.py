from django.shortcuts import redirect
from django.urls import reverse

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # List of URLs that don't require login
        public_urls = [
            reverse('login'),
            reverse('signup'),
            '/about/',
            '/contact/',
        ]
        
        path = request.path
        
        # Check if user is not authenticated and trying to access a protected URL
        if not request.user.is_authenticated and path not in public_urls:
            return redirect('login')
        
        response = self.get_response(request)
        return response

class RemoveSecurityHeadersMiddleware:
    """
    Middleware to remove problematic security headers for HTTP development
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Only proceed if response has headers
        if hasattr(response, 'headers') or hasattr(response, '__delitem__'):
            # Remove headers that cause issues with HTTP
            headers_to_remove = [
                'Cross-Origin-Opener-Policy',
                'Referrer-Policy', 
                'X-Content-Type-Options',
            ]
            
            for header in headers_to_remove:
                try:
                    # Try different ways to remove header
                    if hasattr(response, 'headers') and header in response.headers:
                        del response.headers[header]
                    elif header in response:
                        del response[header]
                except (KeyError, AttributeError, TypeError):
                    # Header doesn't exist or can't be deleted, continue
                    continue
                
        return response