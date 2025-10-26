from odoo import api, models, _
from odoo.exceptions import UserError


class GlobalFraudReport(models.AbstractModel):
    _name = 'report.call_reports.global_fraud_report'
    _description = 'Global Fraud Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['fraud.investigation'].browse(docids[0])
        docs_ids = docs
        customer = self.env['fraud.investigation'].search([('partner_id', '=', docs.partner_id.id)], limit=1)
        frauds = self.env['customer.fraud'].search([('customerId', '=', customer.customerId)])
        fraud_list = []
        for fraud in frauds:
            vals = {
                'date_of_report': fraud.date_of_report,
                'fraud_notes': fraud.fraud_notes,
                'cover_type': fraud.cover_type,
                'cover_group': fraud.cover_group,
                'insurer': fraud.insurer
            }
            fraud_list.append(vals)
        return {
            'doc_model': 'fraud.investigation',
            'data': data,
            'docs': docs,
            'fraud_list': fraud_list
    }