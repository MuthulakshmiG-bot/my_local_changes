/** @odoo-module */

import { registry } from "@web/core/registry"
import { KpiCard } from "./kpi_cart/kpi_cart.js"
import { useService } from "@web/core/utils/hooks"
import { _t } from "@web/core/l10n/translation";
import { loadJS } from "@web/core/assets"
// import { jsonrpc } from "@web/core/network/rpc_service";
const { Component, onWillStart, useRef, onMounted, useState } = owl

export class VeteneryDashboard extends Component {
    setup(){
        this.labtestVisible = false; 
        this.docotor_appointment = false;
        this.chartappointment = useRef("chart")
        this.chartdoctor = useRef("chart1")
        this.doctor_revenue = useRef("chart2")
        this.actionService = useService("action");
        this.state = useState({
            period:0,
    })
        this.orm = useService("orm")
        // this.rpc = useService("rpc")

        onWillStart(async () => {
            await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js")
        })
        onMounted(this.onMounted);
    
}
onMounted() {
    this.ServiceBasedChart()
    this.doctor_based_appointments()
    this.doctors_per_revenue_chart()
    this.getAppointments()
    this.getTodayAppointment()
    this.getAdmittedPatients()
    this.getEmergencyCase()
    this.getLabRequest()
    this.getSurgeryCase()
    this.getRevenue()
}

async onChangePeriod() {
    const period = parseInt(this.state.period);
    this.state.date = luxon.DateTime.now().minus({ days: this.state.period }).toFormat('MM-dd-yyyy HH:mm:ss')
    await this.getAppointments(period);
    await this.getAdmittedPatients(period);
    await this.getEmergencyCase(period);
    await this.getSurgeryCase(period);
    await this.getRevenue(period);
    await this. ServiceBasedChart(period);
    await this.doctor_based_appointments(period);    
    await this.doctors_per_revenue_chart(period)
}

async getAppointments(period) {
    try {
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        let domain = [['appointment_sdate', '>=', startDate]]
        const data = await this.orm.searchCount("medical.appointment", domain)
        const datas = document.getElementById('appointment_count')
        datas.textContent = data
        // this.state.appointments.value = data
    } catch (error) {
        console.error('Error fetching appointments:', error);
    }
}

async onClickAppointmentsBtn(){
    try {
        var self = this;
        const period = parseInt(this.state.period);
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate()
        self.actionService.doAction({
            name: _t("Appointments"),
            res_model: 'medical.appointment',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: "current",
            domain:[['appointment_sdate', '>=', startDate]],
        });
    } catch (error) {
        console.error('Error To going appointments models:', error);

    }
}


async getTodayAppointment() {
    try {
        const startOfToday = new Date();
        startOfToday.setHours(0, 0, 0, 0);

        const endOfToday = new Date();
        endOfToday.setHours(23, 59, 59, 999);
        const startStr = startOfToday.toISOString().slice(0, 19).replace('T', ' ');
        const endStr = endOfToday.toISOString().slice(0, 19).replace('T', ' ');
    
        const data = await this.orm.searchCount("medical.appointment", [
            ['appointment_sdate', '>=', startStr],
            ['appointment_edate', '<=', endStr]
        ]);
        const datas = document.getElementById('todays_appointment_count')
        datas.textContent = data
        // this.state.todays_appointments.value = data

    } catch (error) {
        console.error('Error fetching appointments:', error);

    }

}


async onClickTodayAppointmentBtn(ev) {
    try {
        const startOfToday = new Date();
        startOfToday.setHours(0, 0, 0, 0);
        const endOfToday = new Date();
        endOfToday.setHours(23, 59, 59, 999);
        var self = this;
        const startStr = startOfToday.toISOString().slice(0, 19).replace('T', ' ');
        const endStr = endOfToday.toISOString().slice(0, 19).replace('T', ' ');

        self.actionService.doAction({
            name: _t("Todays Appointment"),
            res_model: 'medical.appointment',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['appointment_sdate', '>=', startStr], ['appointment_edate', '<=', endStr]],
            context: {},
        })

    } catch (error) {
        console.error('Error fetching appointments:', error);

    }


}

async getAdmittedPatients(period) {
    try {
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        let domain = [['hospitalization_date', '>=', startDate]]
        const data = await this.orm.searchCount("medical.inpatient.registration", domain)
        const datas = document.getElementById('pet_details')
        datas.textContent = data
        // this.state.admitted_patients.value = data
    } catch (error) {
        console.error('Error fetching admitted patients', error);

    }

}
async onClickInpatientBtn(ev) {
    try {
        var self = this;
        const period = parseInt(this.state.period);
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        self.actionService.doAction({
            name: _t("Inpatient"),
            res_model: 'medical.inpatient.registration',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['state', 'in', ['free', 'confirmed', 'hospitalized', 'discharge']],
            ['hospitalization_date', '>=', startDate]],
            context: {},

        });

    } catch (error) {
        console.error('Error fetching admitted patients records', error);

    }

}


async getEmergencyCase(period) {
    try {
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        let domain = [['admission_type', '=', 'emergency'],
        ['hospitalization_date', '>=', startDate]]
        const data = await this.orm.searchCount("medical.inpatient.registration", domain)
        const datas = document.getElementById('emergency_cases_count')
        datas.textContent = data;
        // this.state.emergency.value = data

    } catch (error) {
        console.error('Error fetching Emergency case', error);

    }

}

async onClickEmergencyBtn(ev) {
    try {
        var self = this;
        const period = parseInt(this.state.period);
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        self.actionService.doAction({
            name: _t("Emergency Cases"),
            res_model: 'medical.inpatient.registration',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['admission_type', '=', 'emergency'], ['hospitalization_date', '>=', startDate]],
            context: {},
        })

    } catch (error) {
        console.error('Error fetching Emergency case record', error);

    }

}


async getLabRequest() {
    try {
        const currentDate = new Date();
        const year = currentDate.getFullYear();
        const month = String(currentDate.getMonth() + 1).padStart(2, '0');
        const day = String(currentDate.getDate()).padStart(2, '0');
        const formattedDate = `${year}-${month}-${day}`;
        const data = await this.orm.searchCount("medical.patient.lab.test", [
            ['date', '>=', formattedDate + ' 00:00:00'],
            ['date', '<=', formattedDate + ' 23:59:59'],
        ]);
        const datas = document.getElementById('todays_lab_test_count')
        datas.textContent = data
        // this.state.lab_test.value = data;
    } catch (error) {
        console.error('Error fetching lab requests:', error);
    }
}

async onClickLabRequestBtn(ev) {
    try {
        var self = this;
        const currentDate = new Date();
        const year = currentDate.getFullYear();
        const month = String(currentDate.getMonth() + 1).padStart(2, '0');
        const day = String(currentDate.getDate()).padStart(2, '0');
        const formattedDate = `${year}-${month}-${day}`;

        self.actionService.doAction({
            name: _t("Lab Request"),
            res_model: 'medical.patient.lab.test',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['date', '>=', formattedDate + ' 00:00:00'], ['date', '<=', formattedDate + ' 23:59:59']],
            context: {},
        })

    } catch (error) {
        console.error('Error fetching lab requests records:', error);
    }

}

async getSurgeryCase(period) {
    try {
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        let domain = [
            ['date', '>=', startDate]
        ];
        const data = await this.orm.searchCount("medical.surgery", domain)
        const datas = document.getElementById('surgery_count')
        datas.textContent =  data
        // this.state.surgery.value = data

    } catch (error) {
        console.error('Error fetching surgery case', error);

    }

}


async onClickSurgeryCaseBtn(ev) {
    try {
        const period = parseInt(this.state.period);
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        var self = this;
        self.actionService.doAction({
            name: _t("Surgery"),
            res_model: 'medical.surgery',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['date', '>=', startDate]],
            context: {},
        })

    } catch (error) {
        console.error('Error fetching surgery case records', error);

    }

}

async getRevenue(period) {
    try {
        var self = this;
        var startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        var data = await this.orm.call('account.move', 'fetching_all_invoice_total', [0], { startDate })
        const datas = document.getElementById('total_revenue')
        datas.textContent = "$" + data
        // self.state.revenue.value = "$" + data

    } catch (error) {
        console.error('Error fetching Revenue:', error);
    }

    

}

async onClickRevenue(ev) {
    try {
        var self = this;
        const period = parseInt(this.state.period);
        const startDate = luxon.DateTime.now().minus({ days: period }).toISODate();
        self.actionService.doAction({
            name: _t("Total Revenue"),
            res_model: 'account.move',
            views: [[false, 'list'], [false, 'form']],
            view_mode: 'list,form',
            type: 'ir.actions.act_window',
            target: 'current',
            domain: [['payment_state', '=', 'paid'], ['invoice_date', '>=', startDate]],
            context: {},
        })

    } catch (error) {
        console.error('Error fetching Revenue recordss:', error);
    }



}


// chart view
// service_based_appointments
async ServiceBasedChart(period){
    try {
        const startDate = luxon.DateTime
        .now()
        .minus({ days: period })
        .toISODate();

        let domain = [['appointment_sdate', '>=', startDate]]
        const datas = await this.orm.webReadGroup("medical.appointment",domain, ['consultations'], ['consultations:count'])
        const chartCanvas = document.getElementById("service_appointment")
      if (chartCanvas.chart) {
        chartCanvas.chart.destroy(); // Destroy the existing chart instance
      }
      chartCanvas.chart = new Chart(chartCanvas,
            {
                type: 'bar',
                data: {
                    labels: datas.groups.map(row => row.consultations[1]),
                    datasets: [
                        {
                            label: 'Appointments Count',
                            data: datas.groups.map(row => row.__count),
                            backgroundColor: 'rgba(54, 162, 235, 0.2)',
                            borderColor: 'rgba(54, 162, 235, 1)',
                            borderWidth: 1
                        }
                    ]
                }
            }
        );


    } catch (error) {
        console.error('Error fetching appointment chart', error);
    }


}

// doctor_based_appointments
async doctor_based_appointments(period){
    try {
        const startDate = luxon.DateTime
        .now()
        .minus({ days: period })
        .toISODate();
        let domain = [['appointment_sdate', '>=', startDate]]
        const datas = await this.orm.webReadGroup("medical.appointment", domain, ['doctor'], ['doctor:count'])
        const chartCanvas = document.getElementById("doctor_appointment")
      if (chartCanvas.chart1) {
        chartCanvas.chart1.destroy(); 
      }
        chartCanvas.chart1 = new Chart(chartCanvas,
            {
                type: 'bar',
                data: {
                    labels: datas.groups.map(row => row.doctor[1]),
                    datasets: [
                        {
                            label: 'Appointments Count',
                            data: datas.groups.map(row => row.__count),
                            backgroundColor: "rgba(255, 165, 0, 0.5)",
                            borderColor: "rgba(255, 99, 132, 1)",
                            borderWidth: 1
                        }
                    ]
                }
            }
        );


    } catch (error) {
        console.error('Error fetching appointment chart', error);
    }


}

// doctor_based_revenue
async doctors_per_revenue_chart(period) {
    try {
        const startDate = luxon.DateTime
        .now()
        .minus({ days: period })
        .toISODate();
        var data = await this.orm.call('account.move', 'fetching_all_doctors_revenue', [0],{ startDate })
            const chartCanvas = document.getElementById("doctor_revenue")
        if (chartCanvas.chart2) {
            chartCanvas.chart2.destroy(); // Destroy the existing chart instance
        }

        data.forEach(record => {
        });
        const labels = data.map(record => record.doctor_name);
        const revenues = data.map(record => record.revenue);
        
        chartCanvas.chart2 = new Chart(chartCanvas,
            {
                type: 'bar',
                data: {
                    labels:labels,
                    datasets: [
                        {
                            label: 'Revenue',
                            data: revenues,
                            backgroundColor: 'rgba(153, 102, 255, 0.2)', // Light teal with transparency
                            borderColor: 'rgba(75, 192, 192, 1)',
                            borderWidth: 1
                        }
                    ]
                }
            }
        );

    } catch (error) {
        console.error('Error fetching doctor per appointment chart', error);
    }

}














  
}


VeteneryDashboard.template = "vetenery_dashboard.template"
VeteneryDashboard.components = { KpiCard }

registry.category("actions").add("vetenery_dashboard.dashboard", VeteneryDashboard)