from odoo import api, models, _
from odoo.exceptions import UserError


class PolicyDocumentLife(models.AbstractModel):
    _name = 'report.call_reports.noortakaful_group_life_policy_report'
    _description = 'Group Life Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['insurance.policy'].browse(docids[0])
        docs_ids = docs
        primary = self.env['insurance.policy'].search([('partner_id', '=', docs.partner_id.id)], limit=1)
        # primary_member = self.env['insurance.policy'].search([('partner_id', '=', docs.partner_id.id)], limit=1)
        members = self.env['res.partner'].search([('parent_id', '=', primary.partner_id.id)])
        print(str('PRIMARY NAME: ') + str(primary.id))
        print(str('MEMBER COUNT: ') + str(len(members)))

        members_list = []
        for member in members:
            address = str(member.member_street) + '\r\n' + str(member.member_street2) + '\r\n' + str(member.lga_id.name)
            address = address.replace('False', '')
            vals = {
                'name': member.name,
                'address': address,
                'date_of_birth': member.date_of_birth,
                'assured_amount': member.assured_amount,
                'riders': member.riders.name
            }
            members_list.append(vals)
        return {
            'doc_model': 'insurance.policy',
            'data': data,
            'docs': docs,
            'members_list': members_list
    }