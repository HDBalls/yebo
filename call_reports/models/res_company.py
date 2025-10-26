# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
import datetime
from dateutil.relativedelta import relativedelta
import ast
import string
import re


class search(models.Model):
    _inherit = 'res.company'

    stop_image = fields.Binary('Stop')
    caution_image = fields.Binary('Caution')
    go_image = fields.Binary('Go')
    approval_on_claims = fields.Boolean(string='Approval Required on Claims')
    approval_on_quotations = fields.Boolean(string='Approval Required on Quotations')
    approval_on_policies = fields.Boolean(string='Approval Required on Policies')
    generate_leads_from_quotations = fields.Boolean(string='Generate Leads from Quotations', store=True)
    auto_generate_so_from_quotations = fields.Boolean(string='Automatically Generate Sales Orders from Quotations', store=True)
    auto_generate_invoice_from_so = fields.Boolean(string='Automatically Generate Invoices from Sales Orders', store=True)
    auto_confirm_invoice = fields.Boolean(string='Automatically Confirm Invoices', store=True)
    auto_send_discharge_vouchers = fields.Boolean(string='Automatically Send Discharge Vouchers', store=True)
    full_address = fields.Text(string='Full Address', compute='_compute_full_address')
    demo_company = fields.Boolean(string='Demo Company')
    recency_factor_threshold = fields.Integer(string='Recency Threshold', default=1, help='This is calculated based on the last time the customer made a purchase or showed interest in a product from the YEBO.ai mobile app or website.')
    frequency_factor_threshold = fields.Integer(string='Frequency Threshold', default=2, help='This is the number of expected purchases from retail customers and includes both new purchases as well as endorsements. This is a good measure of stickiness.')
    monetary_factor_threshold = fields.Float(string='Monetary Threshold', help='This is the average amount generated per retail customer.')
    claims_factor_threshold = fields.Float(string='Claims Threshold', default=0.3, help='This is the threshold where the claims divided by the monetary value is deemed to be unacceptable. This should be a factor between 0 and 1.0')
    individual_recency_factor_weighting = fields.Float('Recency Weight', default=0.2)
    individual_satisfaction_factor_weighting = fields.Float('Satisfaction Weight', default=0.2)
    individual_frequency_factor_weighting = fields.Float('Frequency Weight', default=0.2)
    individual_monetary_factor_weighting = fields.Float('Monetary Weight', default=0.2)
    individual_claims_factor_weighting = fields.Float('Claims Weight', default=0.2)
    corporate_recency_factor_weighting = fields.Float('Recency Weight', default=0.2)
    corporate_satisfaction_factor_weighting = fields.Float('Satisfaction Weight', default=0.2)
    corporate_frequency_factor_weighting = fields.Float('Frequency Weight', default=0.2)
    corporate_monetary_factor_weighting = fields.Float('Monetary Weight', default=0.2)
    corporate_claims_factor_weighting = fields.Float('Claims Weight', default=0.2)

    # WEIGHTING FOR FRAUD CALCULATIONS
    fraud_document_alteration = fields.Float('Document Alteration Weight', default=0.4)
    fraud_claims_factor_weighting = fields.Float('Previous Claims Weight', default=0.05)
    fraud_location_factor_weighting = fields.Float('Location Weight', default=0.05)
    fraud_product_factor_weighting = fields.Float('Product Weight', default=0.05)
    fraud_rejected_claims_factor_weighting = fields.Float('Rejected Claims Weight', default=0.05)
    fraud_fraudulent_claims_factor_weighting = fields.Float('Fraudulent Claims Weight', default=0.4)

    # WEIGHTING FOR LEARNING ALGORITHM
    lock_weights = fields.Boolean(string='Locked')
    learning_location_weight = fields.Float('Location Weight', default=0.3)
    learning_product_weight = fields.Float('Product Weight', default=0.3)
    learning_customer_weight = fields.Float('Customer Weight', default=0.4)

    learning_location_weight_sales = fields.Float('Location Sales', default=0.3)
    learning_location_weight_fraud = fields.Float('Location Fraud', default=0.4)
    learning_location_weight_claims = fields.Float('Location Claims', default=0.3)
    learning_location_weight_claims_lost = fields.Float(' - Lost', default=0.4)
    learning_location_weight_claims_stolen = fields.Float(' - Stolen', default=0.3)
    learning_location_weight_claims_damaged = fields.Float(' - Damaged', default=0.3)
    learning_product_weight_sales = fields.Float('Product Sales', default=0.3)
    learning_product_weight_fraud = fields.Float('Product Fraud', default=0.4)
    learning_product_weight_claims = fields.Float('Product Claims', default=0.3)
    learning_product_weight_claims_lost = fields.Float(' - Lost', default=0.4)
    learning_product_weight_claims_stolen = fields.Float(' - Stolen', default=0.3)
    learning_product_weight_claims_damaged = fields.Float(' - Damaged', default=0.3)

    # # WATERMARKS
    # watermark = fields.Boolean(string='Watermark', help='Enable it, while you '
    #                                                     'want to apply '
    #                                                     'watermark on your pdf '
    #                                                     'reports')
    # content_text = fields.Char(string='Text', help="Have the text here")
    # watermark_type = fields.Selection([
    #     ('image', 'Image'),
    #     ('text', 'Text'),
    #     ('logo', 'Logo'),
    # ], default='text', help='Select the watermark type')
    # color_picker = fields.Char(string='Color Picker', help='Select the Color')
    # font_size = fields.Integer(string='Font size', default=20,
    #                            help="Mention the font size")
    # background_image = fields.Image(string='Image', help='Select the image')
    # rotating_angle = fields.Float(string='Angle of Rotation',
    #                               help='Mention the angle of rotation')
    @api.depends('street', 'street2')
    def _compute_full_address(self):
        for rec in self:
            if rec.street:
                rec.street = rec.street.upper()
            if rec.street2:
                rec.street2 = rec.street2.upper()
            full_address = ''
            full_address += str(rec.street) + '\r\n' + str(rec.street2) + str(', ') + str(
                rec.city) + '\r\n' + str(rec.state_id.name)
            full_address = full_address.replace('False', '')
            rec.full_address = '\n'.join(el.strip() for el in ((full_address).upper()).split('\n') if el.strip())

    def action_lock_weights(self):
        for rec in self:
            rec.write({
                'lock_weights': True
            })

    def action_unlock_weights(self):
        for rec in self:
            rec.write({
                'lock_weights': False
            })








