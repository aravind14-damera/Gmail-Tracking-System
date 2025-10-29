import re
import base64
from io import BytesIO
from PIL import Image
from models import db, EmailOpen, LinkClick
from datetime import datetime, timezone
from flask import current_app, request

class TrackingService:
    def __init__(self):
        self.tracking_pixel_url = None
    
    def add_tracking_pixel(self, html_body, email_id):
        """Add tracking pixel to HTML email body"""
        # Create tracking pixel URL
        tracking_url = f"/tracking/pixel/{email_id}"
        
        # Add tracking pixel at the end of the email
        tracking_pixel_html = f'<img src="{tracking_url}" width="1" height="1" style="display:none;" alt="" />'
        
        # Insert before closing body tag, or at the end if no body tag
        if '</body>' in html_body:
            html_body = html_body.replace('</body>', f'{tracking_pixel_html}</body>')
        else:
            html_body += tracking_pixel_html
        
        return html_body
    
    def add_link_tracking(self, html_body, email_id):
        """Add tracking to all links in HTML email body"""
        # Find all href attributes in anchor tags
        link_pattern = r'href=["\']([^"\']+)["\']'
        
        def replace_link(match):
            original_url = match.group(1)
            # Skip if it's already a tracking link or if it's a mailto: link
            if '/tracking/link/' in original_url or original_url.startswith('mailto:'):
                return match.group(0)
            
            # Create tracking URL
            tracking_url = f"/tracking/link/{email_id}/{original_url}"
            return f'href="{tracking_url}"'
        
        # Replace all links with tracking versions
        tracked_html = re.sub(link_pattern, replace_link, html_body)
        
        return tracked_html
    
    def process_email_for_tracking(self, html_body, email_id):
        """Process email body to add both pixel and link tracking"""
        # First add link tracking
        tracked_body = self.add_link_tracking(html_body, email_id)
        
        # Then add tracking pixel
        tracked_body = self.add_tracking_pixel(tracked_body, email_id)
        
        return tracked_body
    
    def record_email_open(self, email_id, ip_address, user_agent):
        """Record when an email is opened"""
        try:
            # Check if this is a duplicate open (same IP, same day)
            from datetime import date
            today = date.today()
            
            existing_open = EmailOpen.query.filter(
                EmailOpen.email_id == email_id,
                EmailOpen.ip_address == ip_address,
                db.func.date(EmailOpen.opened_at) == today
            ).first()
            
            if existing_open:
                # Update existing record with new timestamp
                existing_open.opened_at = datetime.now(timezone.utc)
                existing_open.user_agent = user_agent
            else:
                # Create new record
                email_open = EmailOpen(
                    email_id=email_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    opened_at=datetime.now(timezone.utc)
                )
                db.session.add(email_open)
            
            db.session.commit()
            current_app.logger.info(f"Email open recorded for email {email_id}")
            
        except Exception as e:
            current_app.logger.error(f"Error recording email open: {e}")
            db.session.rollback()
    
    def record_link_click(self, email_id, original_url, ip_address, user_agent):
        """Record when a link in an email is clicked"""
        try:
            link_click = LinkClick(
                email_id=email_id,
                original_url=original_url,
                ip_address=ip_address,
                user_agent=user_agent,
                clicked_at=datetime.now(timezone.utc)
            )
            
            db.session.add(link_click)
            db.session.commit()
            
            current_app.logger.info(f"Link click recorded for email {email_id} -> {original_url}")
            
        except Exception as e:
            current_app.logger.error(f"Error recording link click: {e}")
            db.session.rollback()
    
    def generate_tracking_pixel(self):
        """Generate a 1x1 transparent tracking pixel"""
        try:
            # Create a 1x1 transparent PNG image
            img = Image.new('RGBA', (1, 1), (0, 0, 0, 0))
            
            # Convert to bytes
            img_buffer = BytesIO()
            img.save(img_buffer, format='PNG')
            img_buffer.seek(0)
            
            # Return as Flask response
            from flask import Response
            response = Response(img_buffer.getvalue(), mimetype='image/png')
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
            
            return response
            
        except Exception as e:
            current_app.logger.error(f"Error generating tracking pixel: {e}")
            # Fallback: return a simple 1x1 transparent GIF
            gif_data = base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7')
            from flask import Response
            response = Response(gif_data, mimetype='image/gif')
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            return response
    
    def get_tracking_stats(self, email_id):
        """Get tracking statistics for a specific email"""
        try:
            opens = EmailOpen.query.filter_by(email_id=email_id).count()
            clicks = LinkClick.query.filter_by(email_id=email_id).count()
            
            # Get unique opens (by IP address)
            unique_opens = db.session.query(EmailOpen.ip_address).filter_by(email_id=email_id).distinct().count()
            
            # Get unique clicks (by IP address)
            unique_clicks = db.session.query(LinkClick.ip_address).filter_by(email_id=email_id).distinct().count()
            
            return {
                'total_opens': opens,
                'unique_opens': unique_opens,
                'total_clicks': clicks,
                'unique_clicks': unique_clicks
            }
            
        except Exception as e:
            current_app.logger.error(f"Error getting tracking stats: {e}")
            return {
                'total_opens': 0,
                'unique_opens': 0,
                'total_clicks': 0,
                'unique_clicks': 0
            }
    
    def get_recent_activity(self, email_id, limit=10):
        """Get recent tracking activity for an email"""
        try:
            # Get recent opens
            recent_opens = EmailOpen.query.filter_by(email_id=email_id).order_by(
                EmailOpen.opened_at.desc()
            ).limit(limit).all()
            
            # Get recent clicks
            recent_clicks = LinkClick.query.filter_by(email_id=email_id).order_by(
                LinkClick.clicked_at.desc()
            ).limit(limit).all()
            
            # Combine and sort by timestamp
            all_activity = []
            
            for open_event in recent_opens:
                all_activity.append({
                    'type': 'open',
                    'timestamp': open_event.opened_at,
                    'ip_address': open_event.ip_address,
                    'user_agent': open_event.user_agent
                })
            
            for click_event in recent_clicks:
                all_activity.append({
                    'type': 'click',
                    'timestamp': click_event.clicked_at,
                    'ip_address': click_event.ip_address,
                    'user_agent': click_event.user_agent,
                    'url': click_event.original_url
                })
            
            # Sort by timestamp (most recent first)
            all_activity.sort(key=lambda x: x['timestamp'], reverse=True)
            
            return all_activity[:limit]
            
        except Exception as e:
            current_app.logger.error(f"Error getting recent activity: {e}")
            return []

