from odoo import api, models, _
from odoo.exceptions import UserError


class CallReports(models.AbstractModel):
    _name = 'report.call_reports.call_reports_document'
    _description = 'Call Reports'

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['call.report'].browse(docids[0])
        # docs_ids = docs
        primary = self.env['call.report'].search([('id', '=', docs.id)], limit=1)
        members = docs.visited_by_ids
        activities = docs.activity_ids

        members_list = []
        for member in members:
            vals = {
                'name': member.name,
                'job_name': member.job_name,
                'department_name': member.department_name
            }
            members_list.append(vals)

        activities_list = []
        for activity in activities:
            vals = {
                'activity_category': activity.activity_type_id.name,
                'date_deadline': activity.date_deadline,
                'summary': activity.summary,
                'user_id': activity.user_id.name
            }
            activities_list.append(vals)

        return {
            'doc_model': 'call.report',
            'data': data,
            'docs': docs,
            'members_list': members_list,
            'activities_list': activities_list
    }