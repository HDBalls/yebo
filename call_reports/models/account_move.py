from odoo import models, fields
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = 'account.move'

    insurance_id = fields.Many2one('insurance.policy', string='Insurance Policy')
    insurance_type = fields.Many2one(related='insurance_id.assets_type')
    claim_id = fields.Many2one('claim.details', string='Claims')
    insurance_created = fields.Boolean(string='Policy Created')
    ins_invoice_type = fields.Char(string='Invoice Type', default='Policy')
    ins_source = fields.Char(string='Policy Source')
    sales_order_origin = fields.Char('Source SO')
    ins_employee_id_claim = fields.Many2one('hr.employee', string='Raised By',
                                            help='The employee that raised the invoice.')
    ins_employee_id = fields.Many2one('hr.employee', string='Salesperson',
                                      help='The internal user in charge of this contact.')

    def action_create_insurance(self):
        try:
            ins_invoice_type = self.ins_invoice_type
            if self.env.company.approval_on_policies and not self.env.user.has_group('call_report.group_insurance_approver'):
                get_source = self.env['sale.order'].search([('name', '=', self.invoice_origin)], limit=1)
                record_source = get_source.record_source
                create_insurance = self.env['insurance.policy'].sudo().create({
                    'ins_employee_id': get_source.ins_employee_id.id,
                    'user_id': get_source.partner_id.user_id.id,
                    'partner_id': get_source.partner_id.id,
                    'company_id': get_source.partner_id.company_id.id,
                    'yebo_ai': get_source.yebo_ai,
                    'state': 'Awaiting Approval',
                    'endorsement_comments': get_source.endorsement_comments,
                    'so_id': get_source.id,
                    'policy_type': get_source.product_id_asset.id,
                    'amount': get_source.amount_total,
                    'assets_type': get_source.asset_type.id,
                    'asset_value': get_source.asset_value,
                    'duration_type': get_source.duration_type,
                    'policy_duration': get_source.policy_duration,
                    'vehicle_brand': get_source.vehicle_brand.id,
                    'vehicle_model': get_source.vehicle_model.id,
                    'vehicle_type': get_source.vehicle_type.id,
                    'vehicle_usage': get_source.vehicle_usage.id,
                    'license_plate': get_source.license_plate,
                    'vin_sn': get_source.vin_sn,
                    'chassis_sn': get_source.chassis_sn,
                    'EngineNumber': get_source.vin_sn,
                    'CoverType': get_source.coverType,
                    'NumberOfSeats': get_source.seats,
                    'VehicleColour': get_source.vehicle_color,
                    'VehicleRegNo': get_source.license_plate,
                    'VehicleTypeID': get_source.vehicleTypeId.name,
                    'VehicleUsage': get_source.vehicle_usage.name,
                    'manufacture_year': get_source.manufacture_year,
                    'gadget_manufacturer': get_source.gadget_manufacturer,
                    'gadget_type_name': get_source.gadget_type_name,
                    'gadget_serial_number': get_source.gadget_serial_number,
                    'hide_inv_button': True,
                    'awaiting_approval': True
                })
                self.insurance_id = int(create_insurance.id)
                self.insurance_created = True
                self.write({
                    'insurance_id': int(create_insurance.id),
                    'insurance_created': True
                })
                get_source.partner_id.write({'not_exposed': False})
                print('RECORD SOURCE ZERO', record_source)
                if record_source != 'yeboai':
                    print('RECORD SOURCE', record_source)
                    create_insurance.action_get_policy_attachment()
                else:
                    source_record = self.env['api.inputs'].with_user(1).search([('id', '=', get_source.yebo_ai)])
                    if source_record:
                        source_record.write({
                            'back_record': create_insurance.id
                        })

                # Create Approval Record
                approval_record = self.env['transient.approvals'].create(
                    {
                        'company_id': create_insurance.company_id.id,
                        'partner_id': create_insurance.partner_id.id,
                        'approval_item_id': create_insurance._origin.id,
                        'approval_type': 'Policy',
                        'approval_group_type': 'Policies',
                        'approval_status': 'Pending'
                    })
                users = self.env.ref('call_reports.group_insurance_approver').users
                for user in users:
                    if user.company_id == self.company_id:
                        self.activity_schedule('call_reports.ins_alert_policy_approval', user_id=user.id,
                                               note=f'New Policy Awaiting Approval {self.name}',
                                               summary='Policy awaiting approval.')

                admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Approvals')], limit=1).id
                self.env['universal.inbox'].create({
                    'res_id': approval_record._origin.id,
                    'model': 'Approvals',
                    'sub_status': 'Awaiting Approval',
                    'status': 'Unassigned',
                    'inbox_admin_id': admin_id,
                    'approval_type': 'Policy',
                    'description': str(create_insurance.name) + str(' : ') + str(create_insurance.policy_type),
                    'company_id': self.company_id.id
                })
                message = 'The policy has been sent for approval.'
                self.call_rainbow_man(message)

            else:
                get_source = self.env['sale.order'].search([('name', '=', self.invoice_origin)], limit=1)
                record_source = get_source.record_source
                create_insurance = self.env['insurance.policy'].sudo().create({
                    'ins_employee_id': get_source.ins_employee_id.id,
                    'user_id': get_source.partner_id.user_id.id,
                    'partner_id': get_source.partner_id.id,
                    'company_id': get_source.partner_id.company_id.id,
                    'yebo_ai': get_source.yebo_ai,
                    'state': 'confirmed',
                    'endorsement_comments': get_source.endorsement_comments,
                    'so_id': get_source.id,
                    'policy_type': get_source.product_id_asset.id,
                    'amount': get_source.amount_total,
                    'assets_type': get_source.asset_type.id,
                    'asset_value': get_source.asset_value,
                    'duration_type': get_source.duration_type,
                    'policy_duration': get_source.policy_duration,
                    'vehicle_brand': get_source.vehicle_brand.id,
                    'vehicle_model': get_source.vehicle_model.id,
                    'vehicle_type': get_source.vehicle_type.id,
                    'vehicle_usage': get_source.vehicle_usage.id,
                    'license_plate': get_source.license_plate,
                    'vin_sn': get_source.vin_sn,
                    'chassis_sn': get_source.chassis_sn,
                    'EngineNumber': get_source.vin_sn,
                    'CoverType': get_source.coverType,
                    'NumberOfSeats': get_source.seats,
                    'VehicleColour': get_source.vehicle_color,
                    'VehicleRegNo': get_source.license_plate,
                    'VehicleTypeID': get_source.vehicleTypeId.name,
                    'VehicleUsage': get_source.vehicle_usage.name,
                    'manufacture_year': get_source.manufacture_year,
                    'gadget_manufacturer': get_source.gadget_manufacturer_name,
                    'gadget_type_name': get_source.gadget_type_name,
                    'gadget_serial_number': get_source.gadget_serial_number,
                    'hide_inv_button': True,
                    'awaiting_approval': False
                })
                self.write({
                    'insurance_id': int(create_insurance.id),
                    'insurance_created': True
                })

            self.write({
                'insurance_id': int(create_insurance.id),
                'insurance_created': True
                })
            get_source.partner_id.write({'not_exposed': False})


            # REGISTER ASSET
            asset = self.env['customer.assets'].search([('sales_order', '=', get_source.name)])
            if asset:
                asset.write({
                    'policy_id': create_insurance.id,
                    'currently_insured': True
                })
            if record_source != 'yeboai':
                print('ENTERED ATTACHMENT CREATION')
                create_insurance.action_get_policy_attachment()

                # CALL CORNERSTONE
            if self.partner_id.company_id.companyId == '8':
                create_insurance.create_insurance_policy()
                create_insurance.action_copy_insurance_specific_attachment()
                print('ENTERED SECOND CREATION')
            source_record = self.env['api.inputs'].with_user(1).search([('id', '=', get_source.yebo_ai)])
            if source_record:
                source_record.write({
                    'back_record': create_insurance.id
                })
            # else:
            #     source_record = self.env['api.inputs'].with_user(1).search([('id', '=', get_source.yebo_ai)])
            #     if source_record:
            #         source_record.write({
            #             'back_record': create_insurance.id
            #         })

            return {
                'effect': {
                    'fadeout': 'slow',
                    'message': 'Policy has been created.',
                    'type': 'rainbow_man',
                }
            }


        except Exception as e:
            error_model = self.env['exception.handling']
            log = error_model.create({
                'model': self._description,
                'employee_name': self.env.user.name,
                'record_name': self.name,
                'error_message': str(e)
            })
            return {'status': False, 'message': "An error occurred while creating the policy.", "error": str(e)}

    def call_rainbow_man(self, message):
        return {
            'effect': {
                'fadeout': 'slow',
                'message': message,
                'type': 'rainbow_man',
            }
        }



