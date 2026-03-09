from odoo import models, fields, api


class AllInvoice(models.Model):
    _inherit = 'account.move'
    _description = 'invoice.all'
    
    doctor = fields.Char("Doctor")
    
    # orm call with js
    def fetching_all_invoice_total(self,startDate):
        total_amount = 0
        domain = [('invoice_date', '>=', startDate), ('payment_state', '=', 'paid')]
        invoices = self.env['account.move'].search(domain)

        # Calculate total amount from paid invoices
        for invoice in invoices:
            total_amount += invoice.amount_untaxed_signed
        formatted_total_amount = "{:,.2f}".format(total_amount)
        return formatted_total_amount
    
    # orm call with js
    def fetching_all_doctors_revenue(self, startDate):
        doctors_revenue = {}
        domain = [('invoice_date', '>=', startDate), ('payment_state', '=', 'paid')]
        invoices = self.env['account.move'].search(domain)
        
        for invoice in invoices:
            doctor_name = invoice.doctor
            if doctor_name not in doctors_revenue:
                doctors_revenue[doctor_name] = 0
            doctors_revenue[doctor_name] += invoice.amount_untaxed_signed
        
        revenue_list = []
        for doctor, revenue in doctors_revenue.items():
            revenue_list.append({'doctor_name': doctor, 'revenue': revenue})
            
        return revenue_list