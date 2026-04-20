from odoo import models
from markupsafe import Markup
import re
from datetime import date, timedelta


class DiscussChannelExt(models.Model):
    _inherit = 'discuss.channel'

    def message_post(self, **kwargs):
        msg = super().message_post(**kwargs)

        # Only for livechat
        if self.channel_type != 'livechat':
            return msg

        body = kwargs.get('body', '')
        if not body:
            return msg

        # Only normal comment messages
        if kwargs.get('message_type') and kwargs.get('message_type') != 'comment':
            return msg

        bot_partner = self.env.ref('base.partner_root', raise_if_not_found=False)

        author_id = kwargs.get('author_id')
        author_partner = self.env['res.partner'].sudo().browse(author_id) if author_id else False

        # Skip bot own messages
        if bot_partner and author_id == bot_partner.id:
            return msg

        # Skip internal users / operators
        if author_partner and author_partner.user_ids:
            return msg

        message = self._clean_message(body)
        if not message:
            return msg

        # Skip email/system validation messages
        blocked_phrases = [
            'does not look like a valid email',
            'please try again',
            'valid email',
            'email address',
        ]
        if any(phrase in message for phrase in blocked_phrases):
            return msg

        response = self._generate_clinic_response(message)

        if response and bot_partner:
            super(DiscussChannelExt, self).message_post(
                body=Markup("<p>%s</p>" % response.replace("\n", "<br/>")),
                author_id=bot_partner.id,
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        return msg

    def _clean_message(self, body):
        text = re.sub(r'<[^>]+>', '', body or '')
        text = text.replace('&nbsp;', ' ')
        text = text.strip().lower()
        return text

    def _generate_clinic_response(self, message):
        """
        Clinic chatbot response logic.
        """
        message = message.lower()

        # Clinic timings
        if 'timing' in message or 'open' in message or 'working hours' in message:
            return self._get_clinic_timings()

        # Contact info
        if 'contact' in message or 'phone' in message or 'email' in message or 'address' in message:
            return self._get_contact_info()

        # Booking help
        if 'book' in message or 'appointment' in message:
            return (
                "To book an appointment, please go to the Book Appointment page, "
                "select specialization, choose doctor, date, and available time slot, "
                "then submit the form."
            )

        # Specializations
        if 'specialization' in message or 'specializations' in message or 'department' in message:
            return self._get_specializations_info()
        
        # Lab Tests
        if 'lab test' in message or 'tests' in message:
            return self._get_lab_tests_info()

        # Lab Packages
        if 'lab package' in message or 'packages' in message:
            return self._get_lab_packages_info()

        # Doctor availability
        if 'available' in message or 'slot' in message or 'free' in message or 'tomorrow' in message or 'today' in message:
            return self._handle_doctor_availability(message)

        # Doctor list / doctor name
        if 'doctor' in message or 'doctors' in message or 'dr' in message or self._find_doctor_by_message(message):
            doctor = self._find_doctor_by_message(message)
            if doctor:
                return f"{doctor.name} is available. Please select a date and time slot on the booking page."
            return self._get_doctors_info()

        return (
            "Welcome to our clinic. I can help you with clinic timings, contact details, "
            "doctor information, specializations, and appointment booking help."
        )

    def _get_clinic_timings(self):
        timings = self.env['ir.config_parameter'].sudo().get_param(
            'clinic_appointment.clinic_timings',
            default='Monday to Saturday: 9:00 AM to 6:00 PM'
        )
        return f"Our clinic timings are: {timings}"

    def _get_contact_info(self):
        params = self.env['ir.config_parameter'].sudo()
        phone = params.get_param('clinic_appointment.contact_phone', default='Not available')
        email = params.get_param('clinic_appointment.contact_email', default='Not available')
        address = params.get_param('clinic_appointment.contact_address', default='Not available')

        return (
            f"Contact details:\n"
            f"- Phone: {phone}\n"
            f"- Email: {email}\n"
            f"- Address: {address}"
        )

    def _get_doctors_info(self):
        doctors = self.env['clinic.employee'].sudo().search([
            ('role', '=', 'doctor'),
            ('active', '=', True)
        ])
        if not doctors:
            return "Doctor information is not available right now."

        names = doctors.mapped('name')
        return "Available doctors: " + ", ".join(names)

    def _get_specializations_info(self):
        specializations = self.env['clinic.specialization'].sudo().search([])
        if not specializations:
            return "Specializations are not available right now."

        names = specializations.mapped('name')
        return "Available specializations: " + ", ".join(names)
    
    def _get_lab_tests_info(self):
        tests = self.env['clinic.lab.test'].sudo().search([])

        if not tests:
            return "No lab tests available."

        names = tests.mapped('name')
        return "Available lab tests:\n" + "\n".join(f"- {name}" for name in names)
    
    def _get_lab_packages_info(self):
        packages = self.env['clinic.lab.package'].sudo().search([])

        if not packages:
            return "No lab packages available."

        names = packages.mapped('name')
        return "Available lab packages:\n" + "\n".join(f"- {name}" for name in names)


    def _handle_doctor_availability(self, message):
        doctor = self._find_doctor_by_message(message)
        if not doctor:
            return "Please specify the doctor name to check availability."

        requested_date = self._extract_requested_date(message)

        # If your appointment_date is a Date field and appointment_time stores time info
        appointments = self.env['clinic.appointment'].sudo().search([
            ('doctor_id', '=', doctor.id),
            ('appointment_date', '=', requested_date),
            ('state', 'in', ['draft', 'confirmed'])
        ])

        if appointments:
            return (
                f"{doctor.name} has appointments on {requested_date}. "
                f"Please check the booking page for available time slots."
            )

        return (
            f"{doctor.name} is available on {requested_date}. "
            f"Please select a time slot on the booking page."
        )

    def _find_doctor_by_message(self, message):
        doctors = self.env['clinic.employee'].sudo().search([
            ('role', '=', 'doctor'),
            ('active', '=', True)
        ])

        normalized_message = self._normalize_text(message)

        for doctor in doctors:
            doctor_name = self._normalize_text(doctor.name or '')
            if doctor_name and doctor_name in normalized_message:
                return doctor

            # Also match without "dr" prefix if present
            doctor_name_without_dr = re.sub(r'\bdr\b', '', doctor_name).strip()
            if doctor_name_without_dr and doctor_name_without_dr in normalized_message:
                return doctor

        return False

    def _normalize_text(self, text):
        text = (text or '').lower()
        text = text.replace('.', ' ')
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def _extract_requested_date(self, message):
        today = date.today()

        if 'tomorrow' in message:
            return today + timedelta(days=1)

        if 'today' in message:
            return today

        return today