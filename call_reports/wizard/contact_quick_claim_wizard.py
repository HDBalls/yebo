import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError


class CustomerQuickClaimView(models.TransientModel):
    _name = "contact.quick.claim.wizard"
    _description = "Customer Quick Claim View Wizard"

    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    claim_id = fields.Many2one('claim.details', string='Claim')
    fraud_probability = fields.Float(related='claim_id.fraud_probability')
    fraud_prob_progress = fields.Float(related='claim_id.fraud_prob_progress')
    max_rate = fields.Integer(related='claim_id.max_rate')
    incident_type_name = fields.Char(related='claim_id.incident_type_name')
    partner_id = fields.Many2one(related='claim_id.partner_id', string='Customer')
    lga_id = fields.Many2one(related='claim_id.partner_id.lga_id', string='LGA', help='This is the Local Government of the claimant and will give insight into sales, claims etc in the area.')
    lga_id_id = fields.Integer(related='claim_id.partner_id.lga_id.id', string='LGA ID')
    comment = fields.Html(related='claim_id.partner_id.comment', string='Comments')
    analysis = fields.Html(related='claim_id.analysis')
    product_id = fields.Many2one(related='claim_id.policy_type', string='Product')
    recency_factor_progress = fields.Selection(related='partner_id.recency_factor_progress')
    frequency_factor_progress = fields.Selection(related='partner_id.frequency_factor_progress')
    monetary_factor_progress = fields.Selection(related='partner_id.monetary_factor_progress')
    risk_factor_progress = fields.Selection(related='partner_id.risk_factor_progress')
    claims_factor_progress = fields.Selection(related='partner_id.claims_factor_progress')
    satisfaction_factor_progress = fields.Selection(related='partner_id.satisfaction_factor_progress')
    total_customer_factor = fields.Float(string='Customer Factor')
    company_id = fields.Many2one(related='partner_id.company_id', string='Company')
    fraud_document_alteration = fields.Float(related='partner_id.company_id.fraud_document_alteration')
    fraud_claims_factor_weighting = fields.Float(related='partner_id.company_id.fraud_claims_factor_weighting')
    fraud_location_factor_weighting = fields.Float(related='partner_id.company_id.fraud_location_factor_weighting')
    fraud_product_factor_weighting = fields.Float(related='partner_id.company_id.fraud_product_factor_weighting')
    fraud_rejected_claims_factor_weighting = fields.Float(related='partner_id.company_id.fraud_rejected_claims_factor_weighting')
    fraud_fraudulent_claims_factor_weighting = fields.Float(related='partner_id.company_id.fraud_fraudulent_claims_factor_weighting')
    insurance_count = fields.Integer(compute='compute_count_insurance')
    rejected_claim_count = fields.Integer(compute='compute_count_rejected_claim')
    claim_count = fields.Integer(compute='compute_count_claim')
    trigger = fields.Boolean()
    next_best_action = fields.Char(related='claim_id.next_best_action')
    next_best_action_id = fields.Integer(related='claim_id.next_best_action_id')
    stop_image = fields.Binary(related='company_id.stop_image', string='.')
    caution_image = fields.Binary(related='company_id.caution_image', string='.')
    go_image = fields.Binary(related='company_id.go_image', string='.')

    # PRODUCT
    num_sales = fields.Integer(compute='compute_num_sales')
    num_claims = fields.Integer(compute='compute_num_claims')
    num_claims_per = fields.Float(compute='compute_num_claims_per')
    num_frauds = fields.Integer(compute='compute_num_frauds')
    num_frauds_per = fields.Float(compute='compute_num_frauds_per')
    num_lost = fields.Integer(compute='compute_num_lost')
    num_lost_per = fields.Float(compute='compute_num_lost_per')
    num_stolen = fields.Integer(compute='compute_num_stolen')
    num_stolen_per = fields.Float(compute='compute_num_stolen_per')
    num_damaged = fields.Integer(compute='compute_num_damaged')
    num_damaged_per = fields.Float(compute='compute_num_damaged_per')

    # LOCATION
    numl_sales = fields.Integer(compute='compute_numl_sales')
    numl_claims = fields.Integer(compute='compute_numl_claims')
    numl_claims_per = fields.Float(compute='compute_numl_claims_per')
    numl_frauds = fields.Integer(compute='compute_numl_frauds')
    numl_frauds_per = fields.Float(compute='compute_numl_frauds_per')
    numl_lost = fields.Integer(compute='compute_numl_lost')
    numl_lost_per = fields.Float(compute='compute_numl_lost_per')
    numl_stolen = fields.Integer(compute='compute_numl_stolen')
    numl_stolen_per = fields.Float(compute='compute_numl_stolen_per')
    numl_damaged = fields.Integer(compute='compute_numl_damaged')
    numl_damaged_per = fields.Float(compute='compute_numl_damaged_per')

    @api.depends('trigger', 'claim_count')
    def compute_count_claim(self):
        for record in self:
            record.claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id)])

    @api.depends('trigger', 'rejected_claim_count')
    def compute_count_rejected_claim(self):
        for record in self:
            record.rejected_claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('claim_rejected', '=', True)])

    @api.depends('trigger', 'insurance_count')
    def compute_count_insurance(self):
        for record in self:
            record.insurance_count = self.env['insurance.policy'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('company_id', '=', self.company_id.id)])

    @api.depends('trigger', 'num_sales')
    def compute_num_sales(self):
        for record in self:
            record.num_sales = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('trigger', 'num_claims')
    def compute_num_claims(self):
        for record in self:
            record.num_claims = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('trigger', 'num_frauds')
    def compute_num_frauds(self):
        for record in self:
            record.num_frauds = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('trigger', 'num_lost')
    def compute_num_lost(self):
        for record in self:
            record.num_lost = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('trigger', 'num_stolen')
    def compute_num_stolen(self):
        for record in self:
            record.num_stolen = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('trigger', 'num_damaged')
    def compute_num_damaged(self):
        for record in self:
            record.num_damaged = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('trigger', 'num_claims_per', 'num_sales')
    def compute_num_claims_per(self):
        for record in self:
            if record.num_sales > 0:
                record.num_claims_per = record.num_claims / record.num_sales
            else:
                record.num_claims_per = 0

    @api.depends('trigger', 'num_frauds_per', 'num_claims', 'num_frauds')
    def compute_num_frauds_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_frauds_per = record.num_frauds / record.num_claims
            else:
                record.num_frauds_per = 0

    @api.depends('trigger', 'num_lost_per', 'num_claims')
    def compute_num_lost_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_lost_per = record.num_lost / record.num_claims
            else:
                record.num_lost_per = 0

    @api.depends('trigger', 'num_stolen_per', 'num_claims')
    def compute_num_stolen_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_stolen_per = record.num_stolen / record.num_claims
            else:
                record.num_stolen_per = 0

    @api.depends('trigger', 'num_damaged_per', 'num_claims')
    def compute_num_damaged_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_damaged_per = record.num_damaged / record.num_claims
            else:
                record.num_damaged_per = 0

    # LOCAL GOVERNMENT DATA
    @api.depends('trigger', 'numl_sales')
    def compute_numl_sales(self):
        for record in self:
            record.numl_sales = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('trigger', 'numl_claims')
    def compute_numl_claims(self):
        for record in self:
            record.numl_claims = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('trigger', 'numl_frauds')
    def compute_numl_frauds(self):
        for record in self:
            record.numl_frauds = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', int(self.lga_id.id)), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('trigger', 'numl_lost')
    def compute_numl_lost(self):
        for record in self:
            record.numl_lost = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('trigger', 'numl_stolen')
    def compute_numl_stolen(self):
        for record in self:
            record.numl_stolen = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('trigger', 'numl_damaged')
    def compute_numl_damaged(self):
        for record in self:
            record.numl_damaged = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('trigger', 'numl_claims_per', 'numl_sales')
    def compute_numl_claims_per(self):
        for record in self:
            if record.numl_sales > 0:
                record.numl_claims_per = record.numl_claims / record.numl_sales
            else:
                record.numl_claims_per = 0

    @api.depends('trigger', 'numl_frauds_per', 'numl_claims', 'numl_frauds')
    def compute_numl_frauds_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_frauds_per = record.numl_frauds / record.numl_claims
            else:
                record.numl_frauds_per = 0

    @api.depends('trigger', 'numl_lost_per', 'numl_claims')
    def compute_numl_lost_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_lost_per = record.numl_lost / record.numl_claims
            else:
                record.numl_lost_per = 0

    @api.depends('trigger', 'numl_stolen_per', 'numl_claims')
    def compute_numl_stolen_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_stolen_per = record.numl_stolen / record.numl_claims
            else:
                record.numl_stolen_per = 0

    @api.depends('trigger', 'numl_damaged_per', 'numl_claims')
    def compute_numl_damaged_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_damaged_per = record.numl_damaged / record.numl_claims
            else:
                record.numl_damaged_per = 0

    def action_get_statistics(self):
        print('WAS CALLED')
        for record in self:
            stolen_factor = 0
            product_factor = 0
            altered_pictures = 0
            altered_documents = 0
            alteration_factor = 0
            claim_factor = 0
            rejected_factor = 0

            incident_type_name = self.incident_type_name
            num_attachments_document = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.claim_id.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'document')]))
            num_attachments_plain = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.claim_id.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'plain')]))
            num_attachments_pdf = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.claim_id.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'pdf')]))

            num_attachments_doc = num_attachments_document + num_attachments_plain + num_attachments_pdf

            if num_attachments_doc < 1:
                documents_text = 'There are no text based documents to check.'
            else:
                altered_documents = num_attachments_doc - 1
                documents_text = str(num_attachments_doc) + str(' text based documents were found and verified. ') + str(num_attachments_doc - 1) + str(' were altered.')
            num_attachments_picture = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.claim_id.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'image')]))
            if num_attachments_picture < 1:
                pictures_text = 'There are no images to check.'
            else:
                altered_pictures = num_attachments_picture - 1
                pictures_text = str(num_attachments_doc) + str(' images were found. ') + str(num_attachments_picture - 1) + str(' were found online or seen to be altered.')
            customer_text = 'The customer has made ' + str(record.claim_count) + ' claim in the past of which ' + str(record.rejected_claim_count) + ' were rejected.'
            if self.incident_type_name == 'Accident':
                location_product_text = 'Based on the type of incident - ' + str(incident_type_name) + ', neither the customers location statistics nor cover statistics will have an impact on the recommendation.'
            if self.incident_type_name == 'Theft':
                location_product_text = 'In the local government, there have been ' + str(record.numl_stolen) + ' cases of theft of the product.' + '\r\n'
                if record.numl_stolen_per == 0:
                    location_product_text = location_product_text + '\r\n' + ' The recorded rate of theft does not have any effect on the validity of this claim.'
                elif 0 < record.numl_stolen_per < 10:
                    location_product_text = location_product_text + '\r\n' + ' Based on the theft rate of ' + str(record.numl_stolen_per) + '\r\n' + '. This is within range of expected ' + str(self.incident_type_name) + 's in the location.'
                else:
                    location_product_text = location_product_text + '\r\n' + ' There is a high rate of theft of this asset in the area - ' + str(record.numl_stolen_per) + ' and has an effect on the recommendation.'
                stolen_factor = record.numl_stolen_per * record.fraud_location_factor_weighting
            if self.incident_type_name == 'Damage':
                location_product_text = 'Based on the type of incident - ' + str(incident_type_name) + ', location has a minimal impact on the recommendation.' + '\r\n'
                if record.numl_damaged_per == 0:
                    location_product_text = location_product_text + '\r\n' + ' The recorded rate of damage does not have any effect on the validity of the claim.' + '\r\n'
                elif 0 < record.numl_damaged_per < 10:
                    location_product_text = location_product_text + '\r\n' + ' Based on the damage rate of ' + str(record.numl_damaged_per) + '. This is within range of expected ' + str(self.incident_type_name) + 's.' + '\r\n'
                else:
                    location_product_text = location_product_text + '\r\n' + ' There is a high rate of damage of this asset - ' + str(record.numl_damaged_per) + ' and has an effect on the recommendation. This could be based on a defect or fragility.' + '\r\n'
                product_factor = record.num_damaged_per * record.fraud_product_factor_weighting
            recommendation_text = documents_text + '\r\n' + pictures_text + '\r\n' + customer_text + '\r\n' + location_product_text + '\r\n'
            if altered_pictures > 0 or altered_documents > 0:
                alteration_factor = record.fraud_document_alteration
            if record.claim_count:
                claim_factor = record.claim_count * record.fraud_claims_factor_weighting
            if record.rejected_claim_count:
                rejected_factor = record.rejected_claim_count * record.fraud_rejected_claims_factor_weighting

            fraud_probability = alteration_factor + claim_factor + rejected_factor - product_factor - stolen_factor
            self.claim_id.write({
                'analysis': recommendation_text,
                'fraud_probability': fraud_probability,
                'fraud_prob_progress': fraud_probability
            })
            # record.compute_fraud_probability()
            print(record.claim_id.id)
            print(record.fraud_probability)
            print(record.fraud_prob_progress)
            print('DOCUMENTS')
            print(num_attachments_doc)
            print(num_attachments_document)
            print(num_attachments_plain)
            print(num_attachments_pdf)
            print(num_attachments_picture)
            print('ANALYSIS')
            print(record.analysis)
            # record.reopen_edit_popup_contact_quick_claim_view()
            form_view_id = self.env.ref("call_reports.res_partner_quick_popup_claim_wizard").id
            print('ENTER POPUP')
            print(self.id)
            print(form_view_id)
            # return {'name': 'Contact Summary & Statistics',
            #         'type': 'ir.actions.act_window',
            #         'view_type': 'form',
            #         'res_model': 'contact.quick.claim.wizard',
            #         'view_mode': 'form',
            #         'view_id': form_view_id,
            #         'target': 'new',
            #         # 'domain': [('id', '=', self.id)],
            #         # 'context': "{'id': " + str(self.id) + "}",
            #         'res_id': self.id
            #         }

    def reopen_edit_popup_contact_quick_claim_view(self):
        self.ensure_one()
        form_view_id = self.env.ref("call_reports.res_partner_quick_popup_claim_wizard").id
        print('ENTER POPUP')
        print(self.id)
        print(form_view_id)
        return {'name': 'Contact Summary & Statistics',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'contact.quick.claim.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                # 'domain': [('id', '=', self.id)],
                # 'context': "{'id': " + str(self.id) + "}",
                'res_id': self.id
                }






