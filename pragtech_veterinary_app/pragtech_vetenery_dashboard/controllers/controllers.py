# -*- coding: utf-8 -*-
# from odoo import http


# class DashboardVet(http.Controller):
#     @http.route('/dashboard_vet/dashboard_vet', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/dashboard_vet/dashboard_vet/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('dashboard_vet.listing', {
#             'root': '/dashboard_vet/dashboard_vet',
#             'objects': http.request.env['dashboard_vet.dashboard_vet'].search([]),
#         })

#     @http.route('/dashboard_vet/dashboard_vet/objects/<model("dashboard_vet.dashboard_vet"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('dashboard_vet.object', {
#             'object': obj
#         })

