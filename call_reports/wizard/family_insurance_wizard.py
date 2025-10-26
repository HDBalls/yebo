import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError


class FamilyHealthInsurance(models.TransientModel):
    _name = "family.insurance.wizard"
    _description = "Family Insurance Wizard"

    full_name = fields.Char('Full Name')
    date_of_birth = fields.Date('Date of Birth')
    photo_field = fields.Binary('Photograph')
    primary_member = fields.Boolean()
    c_relationship = fields.Many2one('lov.others.type', string='Relationship', required=False, domain="[('lov_type', '=', 'dependant_relationship'), ('char_filter', '=', 'family')]")
    c_relationship_name = fields.Char(related='c_relationship.name')
    relationship_gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    processed = fields.Boolean('Processed', default=False)
    for_edit = fields.Boolean('For Edit', default=False)
    description = fields.Html('Description')
    asset_value = fields.Float('Asset Value')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    quotation_id = fields.Many2one('sale.order', string='Quotation')
    quotation_id_terms = fields.Html(related='quotation_id.product_terms')
    quotation_id_company = fields.Many2one(related='quotation_id.partner_company_id')
    quotation_id_form = fields.Char(related='quotation_id.product_form_view')
    include_asset = fields.Boolean('Include', default=True)

    sub_asset_id = fields.Many2one('product.sub.assets', string='Family Member')
    sub_asset_id_form = fields.Char(related='sub_asset_id.product_sub_asset_form')
    sub_asset_id_quotation_id = fields.Many2one(related='sub_asset_id.quotation_id')

    def action_write_family_details(self):
        comment = False
        dependant_product = self.env['product.template'].with_user(1).search([('sub_asset_type', '=', 'Family'), ('company_id', '=', self.quotation_id_company.id)], limit=1)

        values = ({
            'quotation_id': self.quotation_id.id,
            'c_relationship': self.c_relationship.id,
            'full_name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'relationship_gender': self.relationship_gender,
            'product_id_sub_asset': dependant_product.id,
            'include_asset': self.include_asset
        })
        purchase_units = len(self.env['product.sub.assets'].search([('quotation_id', '=', self.quotation_id.id), ('include_asset', '=', True)]))
        self.quotation_id.write({
            'purchase_units': purchase_units
        })
        if not self.for_edit:
            dependant = self.sub_asset_id.with_user(1).create(values)
            dependant.write({
                'for_edit': True,
                'unique_id': self.id,
                'comments': comment
            })
            self.write({
                'for_edit': True
            })
        else:
            # print(str('FOR EDIT: ') + str(self.id))
            dependant = self.env['product.sub.assets'].with_user(1).search(
                [('unique_id', '=', self.id), ('quotation_id', '=', self.quotation_id.id)], limit=1)
            if dependant:
                dependant.with_user(1).write(values)

        form_view = self.quotation_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Dependant Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.quotation_id)
                    }

    def action_add_dependant(self):
        dependent = self.env['res.partner']
        dependent.create({
            'parent_id': self.partner_id.id,
            'name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'c_relationship': self.c_relationship,
            'relationship_gender': self.relationship_gender,
            'dependant': True,
            'image_1920': self.photo_field
            })
        self.write({
            'processed': True
        })

    def action_cancel_family_details(self):
        form_view = self.sub_asset_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Dependant Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.sub_asset_id_quotation_id)
                    }









