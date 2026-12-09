'''
CREATE DATABASE IF NOT EXISTS sistema_alertas_temprana;
USE sistema_alertas_temprana;

CREATE TABLE IF NOT EXISTS usuario (
    id_usuario INT PRIMARY KEY AUTO_INCREMENT,
    nombre_usuario VARCHAR(50) NOT NULL,
    contrasena VARCHAR(50) NOT NULL,
    rol VARCHAR(20) DEFAULT 'docente'
);
INSERT INTO usuario (nombre_usuario, contrasena, rol) VALUES
('director', '123', 'director'),
('docente', '123', 'docente');

CREATE TABLE IF NOT EXISTS alumno (
    id_alumno INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    curp VARCHAR(20),
    grupo VARCHAR(20),
    tutor VARCHAR(100)
);
INSERT INTO alumno (id_alumno, nombre, curp, grupo, tutor) VALUES
(1, 'Alumno 1', 'XXXX', 'Grupo 1', 'Mamá de Alumno 1'),
(2, 'Alumno 2', 'XXXX', 'Grupo 1', 'Mamá de Alumno 2'),
(3, 'Alumno 3', 'XXXX', 'Grupo 1', 'Mamá de Alumno 3'),
(4, 'Alumno 4', 'XXXX', 'Grupo 1', 'Mamá de Alumno 4'),
(5, 'Alumno 5', 'XXXX', 'Grupo 1', 'Mamá de Alumno 5');

CREATE TABLE IF NOT EXISTS docente (
    id_docente INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    grupo VARCHAR(20)
);
INSERT INTO docente (id_docente, nombre, grupo) VALUES
(1, 'Panchito', 'Grupo 1'),
(2, 'Maestra Ana', 'Grupo 2');

CREATE TABLE IF NOT EXISTS asistencia (
    id_registro INT PRIMARY KEY,
    tipo VARCHAR(20) NOT NULL,
    fecha_hora VARCHAR(30),
    detalle VARCHAR(200)
);

CREATE TABLE IF NOT EXISTS justificante (
    id_justificante INT PRIMARY KEY,
    motivo VARCHAR(200) NOT NULL,
    imagen VARCHAR(300),
    fecha VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS incidencia (
    id_incidencia INT PRIMARY KEY,
    tipo VARCHAR(20),
    descripcion VARCHAR(300),
    fecha VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS aviso (
    id_aviso INT PRIMARY KEY,
    destinatario VARCHAR(50),
    asunto VARCHAR(100),
    mensaje VARCHAR(500),
    fecha VARCHAR(30)
);
INSERT INTO aviso (id_aviso, destinatario, asunto, mensaje, fecha) VALUES
(1, 'Todos los docentes', 'Bienvenidos', 'Bienvenidos al sistema', '20/11/2026');

CREATE TABLE IF NOT EXISTS itinerario (
    id_itinerario INT PRIMARY KEY,
    motivo VARCHAR(100),
    fecha_cita VARCHAR(30),
    hora VARCHAR(20),
    detalles VARCHAR(300)
);
#docente-123
#director-123


'''
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import calendar
import mysql.connector
import csv
import os
from tkcalendar import DateEntry
from PIL import Image, ImageDraw, ImageTk

HOST_SERVIDOR = "localhost"
DB_CONFIG = {
    "host": HOST_SERVIDOR,
    "user": "root",
    "password": "",
    "database": "sistema_alertas_temprana"
}

def conectar():
    return mysql.connector.connect(**DB_CONFIG)

def query(sql, params=None, fetch=False):
    conn = conectar()
    cur = conn.cursor()
    cur.execute(sql, params or ())
    data = cur.fetchall() if fetch else None
    conn.commit()
    cur.close()
    conn.close()
    return data

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text="", bg="#1d5aa8", fg="white", font=("Segoe UI", 11, "bold"), command=None, width=220, height=42, radius=20, **kw):
        kw.pop("relief", None); kw.pop("bd", None); kw.pop("padx", None); kw.pop("pady", None); kw.pop("ipady", None); kw.pop("anchor", None)
        try:
            bg_padre = parent.cget("bg")
        except:
            bg_padre = "#0a1f3a"
        super().__init__(parent, width=width, height=height, bg=bg_padre, highlightthickness=0, bd=0, **kw)
        self._bg = bg; self._fg = fg; self._cmd = command; self._txt = text
        self._font = font; self._bw = width; self._bh = height; self._r = radius
        self.bind("<Button-1>", lambda e: self._cmd() if self._cmd else None)
        self.bind("<Enter>", lambda e: self.config(cursor="hand2"))
        self._dibujar_boton()

    def _puntos_redondeados(self, x1, y1, x2, y2, r):
        import math
        puntos = []
        for a in range(180, 271, 5):
            rad = math.radians(a)
            puntos.append(x1 + r + r * math.cos(rad))
            puntos.append(y1 + r + r * math.sin(rad))
        for a in range(270, 361, 5):
            rad = math.radians(a)
            puntos.append(x2 - r + r * math.cos(rad))
            puntos.append(y1 + r + r * math.sin(rad))
        for a in range(0, 91, 5):
            rad = math.radians(a)
            puntos.append(x2 - r + r * math.cos(rad))
            puntos.append(y2 - r + r * math.sin(rad))
        for a in range(90, 181, 5):
            rad = math.radians(a)
            puntos.append(x1 + r + r * math.cos(rad))
            puntos.append(y2 - r + r * math.sin(rad))
        return puntos

    def _dibujar_boton(self):
        self.delete("all")
        puntos = self._puntos_redondeados(1, 1, self._bw-1, self._bh-1, self._r)
        self.create_polygon(puntos, fill=self._bg, outline=self._bg, smooth=True, splinesteps=30)
        self.create_text(self._bw//2, self._bh//2, text=self._txt, fill=self._fg, font=self._font)

RBtn = RoundedButton
C_BG = "#0a1f3a"
C_BG2 = "#122e55"
C_SIDE = "#071a33"
C_BTN = "#123766"
C_BTN2 = "#1d5aa8"
C_CAMPO = "#2a5a8a"
C_VERDE = "#1faa55"
C_AMARILLO = "#f5c518"
C_ROJO = "#d92b2b"

F_TIT = ("Segoe UI Black", 22)
F_SUB = ("Segoe UI", 12, "bold")
F_TXT = ("Segoe UI", 11)
F_TXT_B = ("Segoe UI", 11, "bold")
F_BTN = ("Segoe UI", 11, "bold")
F_BTN_MENU = ("Segoe UI", 12, "bold")
F_BTN_MENU_DIR = ("Segoe UI", 11, "bold")
TITULO = "Sistema de Alertas Temprana"

def revisar_alertas(grupo=None):
    try:
        if grupo:
            rows = query("SELECT detalle FROM asistencia WHERE tipo='Falta' AND detalle LIKE %s", (f"%{grupo}%",), fetch=True)
        else:
            rows = query("SELECT detalle FROM asistencia WHERE tipo='Falta'", fetch=True)
        conteo = {}
        for (d,) in rows:
            nombre = d.split(" - ")[0] if " - " in d else d
            conteo[nombre] = conteo.get(nombre, 0) + 1
        alertas = []
        for alumno, total in conteo.items():
            if total >= 3:
                alertas.append(f"⚠ {alumno} tiene {total} faltas - CITAR A PADRES")
        return alertas, conteo
    except:
        return [], {}

def color_campana(alertas, conteo):
    if alertas:
        return C_ROJO, f"🔔 {len(alertas)} ALERTAS"
    if any(v >= 2 for v in conteo.values()):
        return C_AMARILLO, "🔔 Cuidado"
    return C_VERDE, "🔔 Todo bien"

def descargar_pdf():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas as pdf_canvas
        ruta = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="reporte_asistencias.pdf")
        if not ruta:
            return
        c = pdf_canvas.Canvas(ruta, pagesize=letter)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, 750, "Reporte de Asistencias - Sistema de Alertas Temprana")
        c.setFont("Helvetica", 11)
        y = 720
        c.drawString(50, y, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        y -= 30
        rows = query("SELECT detalle, tipo, fecha_hora FROM asistencia", fetch=True)
        alertas, _ = revisar_alertas()
        c.drawString(50, y, f"Total registros: {len(rows)} | Alertas +3 faltas: {len(alertas)}")
        y -= 30
        for r in rows[:40]:
            if y < 50:
                c.showPage()
                y = 750
            c.drawString(50, y, f"{r[2]} - {r[0]} - {r[1]}")
            y -= 18
        for a in alertas:
            if y < 50:
                c.showPage()
                y = 750
            c.drawString(50, y, a)
            y -= 18
        c.save()
        messagebox.showinfo("PDF", f"PDF guardado en:\n{ruta}")
    except Exception as e:
        messagebox.showerror("Error PDF", f"Instala reportlab:\npip install reportlab\n\nError: {e}")

def descargar_glosario_bilingue():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.enums import TA_LEFT
        ruta = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="glosario_bilingue.pdf")
        if not ruta:
            return
        doc = SimpleDocTemplate(ruta, pagesize=letter, leftMargin=0.6*inch, rightMargin=0.6*inch, topMargin=0.6*inch, bottomMargin=0.6*inch, title="Glosario Bilingue")
        styles = getSampleStyleSheet()
        estilo_titulo = ParagraphStyle("Titulo", parent=styles["Title"], fontSize=18, leading=22, alignment=TA_LEFT, spaceAfter=6)
        estilo_sub = ParagraphStyle("Sub", parent=styles["Normal"], fontSize=11, leading=14, textColor=colors.HexColor("#122e55"), spaceAfter=12)
        estilo_celda = ParagraphStyle("Celda", parent=styles["Normal"], fontSize=10, leading=13, alignment=TA_LEFT)
        estilo_head = ParagraphStyle("Head", parent=styles["Normal"], fontSize=11, leading=14, textColor=colors.white, fontName="Helvetica-Bold")
        contenido = []
        contenido.append(Paragraph("Glosario Bilingue - Sistema de Alertas Temprana", estilo_titulo))
        contenido.append(Paragraph("Espanol - English / Con definicion corta para que no se corte el texto", estilo_sub))
        glosario = [
            ("Abrir - Archivo", "Open - File", "Ver la lista completa de archivos."),
            ("Agregar", "Add", "Incorporar datos o informacion nueva al sistema."),
            ("Alerta", "Alert", "Aviso que requiere atencion inmediata."),
            ("Alumno", "Student", "Persona que recibe educacion en la institucion."),
            ("Archivo", "File", "Documento digital o fisico con informacion importante."),
            ("Asistencia", "Attendance", "Registro de que una persona estuvo presente en clase."),
            ("Avisos", "Notices / Announcements", "Comunicaciones generales para informar a los usuarios."),
            ("Calificacion", "Grade", "Puntaje que se da por el trabajo escolar."),
            ("Carga Masiva", "Bulk Upload", "Subir muchos datos a la vez con un archivo."),
            ("Cerrar sesion", "Log out", "Salir de tu cuenta en el sistema de forma segura."),
            ("Citatorio", "Summons / Citation", "Llamado a padres para una reunion."),
            ("Contrasena", "Password", "Clave secreta para proteger y entrar a tu cuenta."),
            ("Director", "Principal / School Administrator", "Persona con cargo de gestion en la institucion."),
            ("Docente", "Teacher", "Persona que ensena, profesor."),
            ("Editar", "Edit", "Modificar o cambiar informacion que ya esta registrada."),
            ("Eliminar", "Delete", "Borrar informacion o registros que ya no se necesitan."),
            ("Escuela Primaria", "Elementary School", "Escuela de nivel basico."),
            ("Falta", "Absence", "Cuando un alumno no asiste a clase."),
            ("Grupo", "Group / Class", "Conjunto de alumnos organizados que toman las mismas clases."),
            ("Historial", "History / Record", "Registro completo de acciones, movimientos o eventos pasados."),
            ("Horario", "Schedule / Timetable", "Tabla con las horas y dias en que se hacen las actividades."),
            ("Incidencia", "Incident", "Evento registrado, como llegadas tarde, faltas, etc."),
            ("Inasistencia", "Absence", "Cuando una persona no asiste a clase o a su actividad."),
            ("Justificante", "Excuse Note / Justification", "Documento para explicar o justificar una falta o retardo."),
            ("Nombre", "Name", "Identificacion personal por la que se reconoce a cada usuario."),
            ("Padres de familia", "Parents", "Mama y papa del alumno."),
            ("Reporte", "Report", "Documento que muestra informacion organizada, como estadisticas o resumenes."),
            ("Retardo", "Late Arrival / Tardiness", "Llegada tarde a una clase o cita."),
            ("Tutor", "Parent / Guardian", "Persona responsable del alumno."),
        ]
        datos = [[Paragraph("<b>Espanol</b>", estilo_head), Paragraph("<b>English</b>", estilo_head), Paragraph("<b>Definicion</b>", estilo_head)]]
        for esp, eng, defin in glosario:
            datos.append([Paragraph(esp, estilo_celda), Paragraph(eng, estilo_celda), Paragraph(defin, estilo_celda)])
        tabla = Table(datos, colWidths=[1.7*inch, 1.7*inch, 3.9*inch], repeatRows=1)
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#071a33")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (-1, -1), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3fa")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#122e55")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        contenido.append(tabla)
        contenido.append(Spacer(1, 12))
        contenido.append(Paragraph("Sistema de Alertas Temprana - Control Escolar", estilo_celda))
        doc.build(contenido)
        messagebox.showinfo(TITULO, f"Glosario bilingue guardado en:\n{ruta}")
    except Exception as e:
        messagebox.showerror(TITULO, f"Instala reportlab:\npip install reportlab\n\nError: {e}")


def descargar_csv():
    tipo = messagebox.askyesno(TITULO, "¿Descargar alumnos?\nSí = Alumnos\nNo = Asistencias")
    if tipo:
        ruta = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="reporte_alumnos.csv")
        if not ruta: return
        rows = query("SELECT id_alumno, nombre, grupo, tutor FROM alumno", fetch=True)
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Nombre", "Grupo", "Tutor"])
            for r in rows:
                w.writerow(r)
        messagebox.showinfo("CSV", f"Reporte guardado en:\n{ruta}")
        return
    ruta = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="reporte_asistencias.csv")
    if not ruta:
        return
    rows = query("SELECT detalle, tipo, fecha_hora FROM asistencia", fetch=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Alumno", "Tipo", "Fecha"])
        for r in rows:
            w.writerow(r)
    messagebox.showinfo("CSV", f"Reporte guardado en:\n{ruta}")

class Login:
    def __init__(self, root):
        self.root = root
        self.root.title(TITULO)
        self.root.state('zoomed')
        self.root.configure(bg=C_BG)
        self.intentos = 0
        self.bloqueado_hasta = 0
        
        box = tk.Frame(root, bg=C_SIDE, highlightthickness=2, highlightbackground="#2a4a6e", highlightcolor="#2a4a6e", bd=0)
        box.place(relx=0.5, rely=0.5, anchor="center", width=420, height=580)
        inner = tk.Frame(box, bg=C_SIDE)
        inner.pack(fill="both", expand=True, padx=6, pady=6)
        tk.Label(inner, text="CONTROL ESCOLAR", font=("Segoe UI Black", 24), bg=C_SIDE, fg="white").pack(pady=(40,5))
        tk.Label(inner, text="BIENVENIDO :D", font=("Segoe UI", 11), bg=C_SIDE, fg="#7aa0cc").pack(pady=(0,25))
        tk.Label(inner, text="Usuario:", font=F_SUB, bg=C_SIDE, fg="white", anchor="w").pack(fill="x", padx=40)
        self.u = tk.Entry(inner, font=("Segoe UI", 13), bg=C_CAMPO, fg="white", relief="flat")
        self.u.pack(fill="x", padx=40, pady=8, ipady=10)
        tk.Label(inner, text="Contraseña:", font=F_SUB, bg=C_SIDE, fg="white", anchor="w").pack(fill="x", padx=40, pady=(10,0))
        fila_pass = tk.Frame(inner, bg=C_SIDE)
        fila_pass.pack(fill="x", padx=40, pady=8)
        self.p = tk.Entry(fila_pass, font=("Segoe UI", 13), bg=C_CAMPO, fg="white", relief="flat", show="*")
        self.p.pack(side="left", fill="x", expand=True, ipady=10)
        self.btn_ojo = tk.Button(fila_pass, text="👁️", font=("Segoe UI", 13), bg=C_CAMPO, fg="white", relief="flat", cursor="hand2")
        self.btn_ojo.pack(side="right", padx=(5, 0), ipady=4)
        def mostrar_mientras(event):
            self.p.config(show="")
        def tapar_al_soltar(event):
            self.p.config(show="*")

        self.btn_ojo.bind("<ButtonPress-1>", mostrar_mientras)
        self.btn_ojo.bind("<ButtonRelease-1>", tapar_al_soltar)
        self.btn_login = RBtn(inner, text="INICIAR SESIÓN", bg=C_BTN2, fg="white", font=("Segoe UI Black", 12), command=self.login, width=320, height=50)
        self.btn_login.pack(pady=25)
    def login(self):
        import time
        if time.time() < self.bloqueado_hasta:
            messagebox.showwarning(TITULO, "Espera 30 segundos, hiciste 3 intentos")
            return
        u = self.u.get().lower().strip()
        p = self.p.get().strip()
        try:
            res = query("SELECT nombre_usuario FROM usuario WHERE nombre_usuario=%s AND contrasena=%s", (u, p), fetch=True)
        except Exception as e:
            messagebox.showerror("Error BD", f"No se pudo conectar a la base:\n{e}\n\n¿Ya ejecutaste base.sql? ¿La IP del servidor está bien en HOST_SERVIDOR?")
            return
        if not res:
            self.intentos += 1
            if self.intentos >= 3:
                self.bloqueado_hasta = time.time() + 30
                self.intentos = 0
                messagebox.showwarning(TITULO, "3 intentos fallidos. Espera 30 segundos")
            else:
                quedan = 3 - self.intentos
                messagebox.showerror("Error", f"Usuario o contraseña incorrecto\nTe quedan {quedan} intento(s)")
            return
        self.intentos = 0
        if u == "director":
            info = ("Director", "Escuela Primaria", "Todos")
        else:
            res_grupo = query("SELECT grupo FROM docente WHERE LOWER(nombre)=%s", (u,), fetch=True)
            grupo_real = res_grupo[0][0] if res_grupo else "1°"
            info = ("Docente", u, grupo_real)
        self.root.destroy()
        r = tk.Tk()
        App(r, info[0], info[1], info[2])
        r.mainloop()
    
class App:
    def __init__(self, root, rol, nombre, grupo):
        self.root = root
        self.rol = rol
        self.nombre = nombre
        self.grupo = grupo
        self.root.title("Sistema de alertas temprana :)")
        self.root.state('zoomed')
        self.root.configure(bg=C_BG)
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=1)
        self.cargar_datos_db()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=32, font=F_TXT)
        style.configure("Treeview.Heading", font=F_TXT_B, background=C_SIDE, foreground="white")
        self.side = tk.Frame(root, bg=C_SIDE, width=295)
        self.side.grid(row=0, column=0, sticky="nsew")
        self.side.grid_propagate(False)
        tk.Label(self.side, text=f"Panel\n{rol.upper()}", font=("Segoe UI Black", 16), bg=C_SIDE, fg="white").pack(pady=18)
        if rol == "Director":
            mods = [("Inicio", self.inicio_dir), ("Alumnos", self.panel_alumnos_pro), ("Docentes", self.panel_docentes), ("Alertas", self.panel_alertas), 
                    ("Historial", self.panel_historial), ("Avisos", self.panel_avisos_director), ("Carta Compromiso", self.panel_citatorio)]
        else:
            mods = [("Inicio", self.inicio_docente), ("Asistencias", self.panel_asistencias), ("Incidencias", self.panel_incidencias), 
                    ("Justificantes", self.panel_justificante), ("Alertas", self.panel_alertas)]
        for n, fn in mods:
            b = tk.Button(self.side, text=f"  {n}", bg=C_BTN, fg="white", font=F_BTN_MENU_DIR if rol=="Director" else F_BTN_MENU, relief="flat", anchor="w", 
                          padx=12, command=lambda f=n: self.mostrar(f))
            b.pack(fill="x", padx=12, pady=4, ipady=7)
        tk.Label(self.side, text="DESCARGAR REPORTE", font=F_SUB, bg=C_SIDE, fg="white").pack(pady=(12,5))
        tk.Button(self.side, text="📄 Descargar PDF", bg=C_BTN2, fg="white", font=F_BTN, command=descargar_pdf).pack(fill="x", padx=12, pady=3, ipady=8)
        tk.Button(self.side, text="  Cerrar Sesión", bg="#5c1a1a", fg="white", font=F_BTN_MENU, relief="flat", command=self.cerrar).pack(side="bottom", fill="x", padx=12, pady=15, ipady=8)
        self.cont = tk.Frame(root, bg=C_BG)
        self.cont.grid(row=0, column=1, sticky="nsew")
        self.cont.rowconfigure(0, weight=1)
        self.cont.columnconfigure(0, weight=1)
        self.paneles = {}
        for n, fn in mods:
            p = tk.Frame(self.cont, bg=C_BG)
            p.grid(row=0, column=0, sticky="nsew")
            fn(p)
            self.paneles[n] = p
        p_cm = tk.Frame(self.cont, bg=C_BG)
        p_cm.grid(row=0, column=0, sticky="nsew")
        self.panel_carga_masiva(p_cm)
        self.paneles["Carga Masiva"] = p_cm
        self.mostrar("Inicio")
    def cargar_datos_db(self):
        try:
            if self.rol == "Docente":
                rows = query("SELECT tipo FROM asistencia WHERE detalle LIKE %s", (f"%{self.grupo}%",), fetch=True)
            else:
                rows = query("SELECT tipo FROM asistencia", fetch=True)
            self.contador = {"Asistencia": 0, "Retardo": 0, "Falta": 0, "Justificante": 0}
            for (t,) in rows:
                if t in self.contador:
                    self.contador[t] += 1
            if self.rol == "Docente":
                self.alumnos = [r[0] for r in query("SELECT nombre FROM alumno WHERE grupo=%s", (self.grupo,), fetch=True)]
            else:
                self.alumnos = [r[0] for r in query("SELECT nombre FROM alumno", fetch=True)]
            if not self.alumnos:
                self.alumnos = ["Alumno 1", "Alumno 2", "Alumno 3", "Alumno 4", "Alumno 5"]
            self.historial_asist = [f"{r[2]} - {r[0]} - {r[1]}" for r in query("SELECT tipo, fecha_hora, detalle FROM asistencia", fetch=True)]
            self.historial_just = [r[0] for r in query("SELECT motivo FROM justificante", fetch=True)]
            self.historial_incid = [r[0] for r in query("SELECT descripcion FROM incidencia", fetch=True)]
            self.avisos = [r[0] for r in query("SELECT mensaje FROM aviso", fetch=True)]
            self.citatorios = query("SELECT motivo, fecha_cita, hora, detalles FROM itinerario", fetch=True)
            notif = query("SELECT descripcion FROM incidencia", fetch=True)
            self.notificaciones = [r[0] for r in notif] if notif else ["Sin notificaciones"]
        except Exception as e:
            messagebox.showerror("Error BD", f"No se pudo cargar datos:\n{e}")
            self.contador = {"Asistencia": 0, "Retardo": 0, "Falta": 0, "Justificante": 0}
            self.alumnos = ["Alumno 1", "Alumno 2", "Alumno 3", "Alumno 4", "Alumno 5"]
            self.historial_asist = []
            self.historial_just = []
            self.historial_incid = []
            self.avisos = []
            self.notificaciones = []
            self.citatorios = []
    def mostrar(self, n):
        self.paneles[n].tkraise()
        try:
            alertas, conteo = revisar_alertas(self.grupo if self.rol == "Docente" else None)
            col, texto = color_campana(alertas, conteo)
            self.lbl_campana.config(text=f"  {texto}  ", bg=col, fg="white" if col != C_AMARILLO else "black")
        except:
            pass
        if n == "Inicio":
            self.root.after(100, self.dibujar)
    def cerrar(self):
        if messagebox.askyesno(TITULO, "¿Seguro que quieres cerrar sesión?"):
            self.root.destroy()
            r = tk.Tk()
            Login(r)
            r.mainloop()
    def encabezado(self, parent, t):
        f = tk.Frame(parent, bg=C_BG)
        f.pack(fill="x", padx=20, pady=12)
        tk.Label(f, text=t.upper(), font=F_TIT, bg=C_BG, fg="white").pack(side="left")
        alertas, conteo = revisar_alertas(self.grupo if self.rol == "Docente" else None)
        col, texto = color_campana(alertas, conteo)
        self.lbl_campana = tk.Label(f, text=f"  {texto}  ", font=F_BTN, bg=col, fg="white" if col != C_AMARILLO else "black", padx=10, pady=5)
        self.lbl_campana.pack(side="right")
    def panel_alertas(self, parent):
        self.encabezado(parent, "Alertas - Motor de Alertas")
        marco = tk.Frame(parent, bg="white")
        marco.pack(fill="both", expand=True, padx=15, pady=10)
        if not hasattr(self, "revisadas"):
            self.revisadas = set()
        alertas, conteo = revisar_alertas(self.grupo if self.rol == "Docente" else None)
        tk.Label(marco, text="Regla: Si un alumno tiene MÁS DE 3 FALTAS, se manda alerta y se debe citar a padres.", font=F_TXT, bg="white").pack(padx=10, pady=10, anchor="w")
        tabla = ttk.Treeview(marco, columns=("Alumno", "Faltas", "Estado"), show="headings", height=12)
        for c in ("Alumno", "Faltas", "Estado"):
            tabla.heading(c, text=c)
            tabla.column(c, width=150, anchor="center")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)
        for alumno in self.alumnos:
            total = conteo.get(alumno, 0)
            estado = "✅ Revisada" if alumno in self.revisadas else ("🔴 ALERTA - Citar padres" if total >= 3 else ("🟡 Cuidado" if total == 2 else "🟢 Bien"))
            tabla.insert("", "end", values=(alumno, total, estado))
        def actualizar():
            for i in tabla.get_children(): tabla.delete(i)
            alertas2, conteo2 = revisar_alertas(self.grupo if self.rol == "Docente" else None)
            for alumno in self.alumnos:
                total = conteo2.get(alumno, 0)
                estado = "✅ Revisada" if alumno in self.revisadas else ("🔴 ALERTA - Citar padres" if total >= 3 else ("🟡 Cuidado" if total == 2 else "🟢 Bien"))
                tabla.insert("", "end", values=(alumno, total, estado))
            if alertas2: messagebox.showwarning(TITULO, "\n".join(alertas2))
            else: messagebox.showinfo(TITULO, "Todo bien, ningún alumno tiene +3 faltas")
        def marcar_revisada():
            sel = tabla.selection()
            if not sel:
                messagebox.showwarning(TITULO, "Selecciona un alumno en la tabla")
                return
            alumno = tabla.item(sel[0], "values")[0]
            self.revisadas.add(alumno)
            messagebox.showinfo(TITULO, f"{alumno} marcado como revisado ✅\nYa se habló con sus padres.")
            actualizar()
        
        def actualizar():
            
            for i in tabla.get_children(): tabla.delete(i)
            alertas2, conteo2 = revisar_alertas(self.grupo if self.rol == "Docente" else None)
            for alumno in self.alumnos:
                total = conteo2.get(alumno, 0)
                estado = "✅ Revisada" if alumno in self.revisadas else ("🔴 ALERTA - Citar padres" if total >= 3 else ("🟡 Cuidado" if total == 2 else "🟢 Bien"))
                tabla.insert("", "end", values=(alumno, total, estado))
            if alertas2: messagebox.showwarning(TITULO, "\n".join(alertas2))
            else: messagebox.showinfo(TITULO, "Todo bien, ningún alumno tiene +3 faltas")
        if not hasattr(self, "revisadas"):
            self.revisadas = set()
        
        def marcar_revisada():
            sel = tabla.selection()
            if not sel:
                messagebox.showwarning(TITULO, "Selecciona un alumno en la tabla")
                return
            alumno = tabla.item(sel[0], "values")[0]
            self.revisadas.add(alumno)
            messagebox.showinfo(TITULO, f"{alumno} marcado como revisado ✅\nYa se habló con sus padres.")
            actualizar()
        RBtn(marco, text="✅ Marcar como Revisada", bg=C_VERDE, fg="white", font=F_BTN, width=280, height=34, radius=17, command=marcar_revisada).pack(pady=5)
        RBtn(marco, text="🔄 Revisar Alertas Ahora", bg=C_ROJO, fg="white", font=F_BTN, width=280, height=34, radius=17, command=actualizar).pack(pady=5)
        RBtn(marco, text="📄 Descargar Reporte PDF", bg=C_BTN2, fg="white", font=F_BTN, width=280, height=34, radius=17, command=descargar_pdf).pack(pady=5)
    def panel_carga_masiva(self, parent):
        self.encabezado(parent, "Carga Masiva")
        marco = tk.Frame(parent, bg="white")
        marco.pack(fill="both", expand=True, padx=15, pady=10)
        tk.Label(marco, text="Sube un archivo para dar de alta muchos a la vez", font=F_SUB, bg="white").pack(padx=10, pady=10, anchor="w")
        tk.Label(marco, text="Formato ALUMNOS nombre,curp,grupo,tutor  (sin encabezado, uno por línea)", font=F_TXT, bg="white").pack(padx=10, anchor="w")
        tk.Label(marco, text="Formato DOCENTES nombre,grupo", font=F_TXT, bg="white").pack(padx=10, anchor="w")
        tk.Label(marco, text="Ejemplo alumnos.csv:\nJuan Perez,XXXX,Grupo 1,Mamá Juan\nMaria Lopez,XXXX,Grupo 1,Papá Maria", font=F_TXT, bg="#eef3fa").pack(fill="x", padx=10, pady=10)
        def cargar_alumnos_csv():
            ruta = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
            if not ruta: return
            cont = 0
            with open(ruta, newline="", encoding="utf-8") as f:
                for fila in csv.reader(f):
                    if len(fila) < 4: continue
                    nid = query("SELECT IFNULL(MAX(id_alumno),0)+1 FROM alumno", fetch=True)[0][0]
                    query("INSERT INTO alumno (id_alumno, nombre, curp, grupo, tutor) VALUES (%s,%s,%s,%s,%s)", (nid, fila[0].strip(), fila[1].strip(), fila[2].strip(), fila[3].strip()))
                    cont += 1
            messagebox.showinfo(TITULO, f"Se cargaron {cont} alumnos")
            self.cargar_datos_db()
        def cargar_docentes_csv():
            ruta = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
            if not ruta: return
            cont = 0
            with open(ruta, newline="", encoding="utf-8") as f:
                for fila in csv.reader(f):
                    if len(fila) < 2: continue
                    nid = query("SELECT IFNULL(MAX(id_docente),0)+1 FROM docente", fetch=True)[0][0]
                    query("INSERT INTO docente (id_docente, nombre, grupo) VALUES (%s,%s,%s)", (nid, fila[0].strip(), fila[1].strip()))
                    try:
                        query("INSERT INTO usuario (nombre_usuario, contrasena) VALUES (%s,%s)", (fila[0].strip().lower(), "1234"))
                    except:
                        pass
                    try:
                        query("INSERT INTO usuario (nombre_usuario, contrasena) VALUES (%s,%s)", (fila[0].strip().lower(), "1234"))
                    except:
                        pass
                    cont += 1
            messagebox.showinfo(TITULO, f"Se cargaron {cont} docentes")
        RBtn(marco, text="📂 Cargar Alumnos", bg=C_BTN2, fg="white", font=F_BTN_MENU, 
        width=300, height=34, radius=17, command=cargar_alumnos_csv).pack(pady=8)
        RBtn(marco, text="📂 Cargar Docentes", bg=C_BG2, fg="white", font=F_BTN_MENU, width=300, height=34, radius=17, command=cargar_docentes_csv).pack(pady=8)
    def inicio_dir(self, parent):
        self.encabezado(parent, f"Director {self.nombre}")
        self.f_dir = tk.Frame(parent, bg=C_BG)
        self.f_dir.pack(fill="both", expand=True, padx=15, pady=5)
        self.f_dir.grid_columnconfigure(0, weight=1)
        self.f_dir.grid_columnconfigure(1, weight=1)
        self.f_dir.grid_rowconfigure(0, weight=0)
        self.f_dir.grid_rowconfigure(1, weight=0)
        self.f_dir.grid_rowconfigure(2, weight=0)
        self.f_dir.grid_rowconfigure(3, weight=1)
        self.cards_f = tk.Frame(self.f_dir, bg=C_BG)
        self.cards_f.grid(row=0, column=0, columnspan=2, sticky="ew", pady=8)
        for i in range(6):
            self.cards_f.grid_columnconfigure(i, weight=1)
        self.cards = {}
        cols = ["#27ae60", "#27ae60", "#e74c3c", "#e74c3c", "#e74c3c", "#27ae60"]
        for i, k in enumerate(["Alumnos", "Asistencia", "Retardo", "Falta", "Incidencias", "Justificante"]):
            card = tk.Frame(self.cards_f, bg="white")
            card.grid(row=0, column=i, padx=6, sticky="ew")
            tk.Label(card, text=k, font=F_TXT_B, bg="white", fg=C_BG).pack(pady=(10, 0))
            lbl = tk.Label(card, text="0", font=("Segoe UI Black", 22), bg="white", fg=cols[i])
            lbl.pack(pady=(0, 10))
            destino = "Alumnos" if k == "Alumnos" else ("Alertas" if k == "Incidencias" else "Historial")
            card.bind("<Button-1>", lambda e, d=destino: self.mostrar(d))
            lbl.bind("<Button-1>", lambda e, d=destino: self.mostrar(d))
            card.config(cursor="hand2")
            self.cards[k] = lbl
        self.c_bar = tk.Canvas(self.f_dir, bg="white", height=280, width=350, highlightthickness=0)
        self.c_bar.grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
        self.f_info = tk.Frame(self.f_dir, bg=C_BG) 
        self.f_info.grid(row=1, column=1, sticky="n", padx=6, pady=6)
        self.f_info.grid(row=1, column=1, sticky="ew", padx=6, pady=6)
        self.f_info.grid_columnconfigure(0, weight=1)
        self.f_info.grid_columnconfigure(1, weight=1)
        self.f_info.grid_rowconfigure(0, weight=0)
        self.box_doc = tk.Frame(self.f_info, bg="white")
        self.box_doc.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(self.box_doc, text="DOCENTES PRESENTES", font=F_TXT_B, bg="white", fg=C_BG).pack(pady=(20, 8))
        try:
            total_doc = query("SELECT COUNT(*) FROM docente", fetch=True)[0][0]
        except:
            total_doc = 6
        self.lbl_doc = tk.Label(self.box_doc, text=f"{total_doc}/6", font=("Segoe UI Black", 36), bg="white", fg="#123766")
        self.lbl_doc.pack()
        self.box_avisos_resumen = tk.Frame(self.f_info, bg="white")
        self.box_avisos_resumen.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(self.box_avisos_resumen, text="AVISOS ACTIVOS", font=F_TXT_B, bg="white", fg=C_BG).pack(pady=(20, 8))
        self.lbl_avisos_num = tk.Label(self.box_avisos_resumen, text=str(len(self.avisos)), font=("Segoe UI Black", 36), bg="white", fg="#1d5aa8")
        self.lbl_avisos_num.pack()
        RBtn(self.f_dir, text="📘 Descargar Glosario Bilingüe", bg="#7a3fa0", fg="white", font=F_BTN, width=320, height=34, radius=17, command=descargar_glosario_bilingue).grid(row=2, column=0, columnspan=2, pady=5)
        self.f_notif_inicio = tk.Frame(self.f_dir, bg="white", bd=2, relief="solid")
        self.f_notif_inicio.grid(row=3, column=0, columnspan=2, sticky="nsew", pady=12)
        self.f_notif_inicio.grid_rowconfigure(0, weight=0)
        self.f_notif_inicio.grid_rowconfigure(1, weight=1)
        self.f_notif_inicio.grid_columnconfigure(0, weight=1)
        header = tk.Frame(self.f_notif_inicio, bg=C_SIDE)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(header, text=" NOTIFICACIONES ", font=("Segoe UI Black", 16), bg=C_SIDE, fg="white", padx=15, pady=14).pack(side="left")
        tk.Label(header, text=f"{len(self.notificaciones)} nuevas", font=("Segoe UI", 12, "bold"), bg=C_BTN2, fg="white", padx=14, pady=6).pack(side="right", padx=15)
        canvas_notif = tk.Canvas(self.f_notif_inicio, bg="white", highlightthickness=0, height=160)
        scroll_notif = tk.Scrollbar(self.f_notif_inicio, orient="vertical", command=canvas_notif.yview)
        canvas_notif.configure(yscrollcommand=scroll_notif.set)
        canvas_notif.grid(row=1, column=0, sticky="nsew", padx=18, pady=16)
        scroll_notif.grid(row=1, column=1, sticky="ns", pady=16)
        cont_notif = tk.Frame(canvas_notif, bg="white")
        ventana_notif = canvas_notif.create_window((0, 0), window=cont_notif, anchor="nw")
        canvas_notif.bind("<Configure>", lambda e: canvas_notif.itemconfig(ventana_notif, width=e.width))
        cont_notif.bind("<Configure>", lambda e: canvas_notif.configure(scrollregion=canvas_notif.bbox("all")))
        def _scroll_notif(e):
            canvas_notif.yview_scroll(int(-1*(e.delta/120)), "units")
        canvas_notif.bind("<Enter>", lambda e: canvas_notif.bind_all("<MouseWheel>", _scroll_notif))
        canvas_notif.bind("<Leave>", lambda e: canvas_notif.unbind_all("<MouseWheel>"))
        for n in self.notificaciones:
            card = tk.Frame(cont_notif, bg="#eef3fa", bd=1, relief="solid")
            card.pack(fill="x", pady=8, ipady=12)
            tk.Label(card, text=f"> {n}", font=("Segoe UI", 13, "bold"), bg="#eef3fa", fg=C_BG, anchor="w", wraplength=650, justify="left").pack(fill="x", padx=16, pady=6)
    def dibujar(self):
        if not hasattr(self, 'c_bar'):
            return
        for k in self.cards:
            if k in self.contador:
                self.cards[k].config(text=str(self.contador[k]))
            elif k == "Alumnos":
                self.cards[k].config(text=str(len(self.alumnos)))
            elif k == "Incidencias":
                self.cards[k].config(text=str(len(self.historial_incid)))
        c = self.c_bar
        c.delete("all")
        w = c.winfo_width()
        if w < 100:
            w = 350
        h = 280
        c.create_text(15, 15, text="Grafica", anchor="w", font=F_TXT_B, fill=C_BG)
        max_v = max(self.contador.values()) or 1
        colores = {
    "Alumnos": "#27ae60",
    "Asistencia": "#27ae60",
    "Retardo": "#e74c3c",
    "Falta": "#e74c3c",
    "Incidencias": "#e74c3c",
    "Justificante": "#27ae60",
}
        keys = list(self.contador.keys())
        bw = min(w // 14, 38)
        x = 40
        for i, k in enumerate(keys):
            v = self.contador[k]
            alt = int((v / max_v) * 170)
            y0 = h - 35
            y1 = y0 - alt
            c.create_rectangle(x, y0, x + bw, y1, fill=colores.get(k, "#1e5aa8"), outline="")
            c.create_text(x + bw // 2, y1 - 12, text=str(v), font=F_TXT_B, fill=C_BG)
            c.create_text(x + bw // 2, y0 + 12, text=k, font=("Segoe UI", 9, "bold"), fill=C_BG)
            x += bw + 30
    def inicio_docente(self, parent):
        self.encabezado(parent, f"Docente {self.nombre} - {self.grupo}")
        main = tk.Frame(parent, bg=C_BG)
        main.pack(fill="both", expand=True, padx=20, pady=10)
        self.f_cards_doc = tk.Frame(main, bg=C_BG)
        self.f_cards_doc.pack(fill="x", pady=10)
        for i in range(4):
            self.f_cards_doc.grid_columnconfigure(i, weight=1)
        self.cards_doc = {}
        for i, (k, col) in enumerate([("Asistencias", "#0a2a52"), ("Retardos", "#1e5aa8"), ("Faltas", "#0a2a52"), ("Justificantes", "#2a5a8a")]):
            card = tk.Frame(self.f_cards_doc, bg="white")
            card.grid(row=0, column=i, padx=8, sticky="ew")
            tk.Label(card, text=k.upper(), font=F_TXT_B, bg="white", fg=C_BG).pack(pady=(15, 2))
            lbl = tk.Label(card, text="0", font=("Segoe UI Black", 30), bg="white", fg=col)
            lbl.pack(pady=(0, 15))
            self.cards_doc[k] = lbl
        bf = tk.Frame(main, bg=C_BG)
        bf.pack(fill="x", pady=5)
        RBtn(bf, text="📘 Descargar Glosario Bilingüe", bg="#7a3fa0", fg="white", font=F_BTN, width=320, height=34, radius=17, command=descargar_glosario_bilingue).pack(anchor="center")
        f_avisos = tk.Frame(main, bg="white", bd=2, relief="solid"); f_avisos.pack(fill="both", expand=True, pady=15)
        header = tk.Frame(f_avisos, bg=C_SIDE); header.pack(fill="x")
        tk.Label(header, text="  AVISOS ", font=("Segoe UI Black", 16), bg=C_SIDE, fg="white", padx=15, pady=14).pack(side="left")
        tk.Label(header, text=f"{len(self.avisos)} nuevos", font=("Segoe UI", 12, "bold"), bg="#1d5aa8", fg="white", padx=14, pady=6).pack(side="right", padx=15)
        cont_avisos = tk.Frame(f_avisos, bg="white"); cont_avisos.pack(fill="both", expand=True, padx=18, pady=16)
        for av in self.avisos:
            card = tk.Frame(cont_avisos, bg="#eef3fa", bd=1, relief="solid")
            card.pack(fill="x", pady=8, ipady=12)
            tk.Label(card, text=f"> {av}", font=("Segoe UI", 13, "bold"), bg="#eef3fa", fg=C_BG, anchor="w", wraplength=900, justify="left").pack(fill="x", padx=16, pady=6)
        self.root.after(200, self.actualizar_cards_doc)
    def actualizar_cards_doc(self):
        if not hasattr(self, 'cards_doc'):
            return
        self.cards_doc["Asistencias"].config(text=str(self.contador["Asistencia"]))
        self.cards_doc["Retardos"].config(text=str(self.contador["Retardo"]))
        self.cards_doc["Faltas"].config(text=str(self.contador["Falta"]))
        self.cards_doc["Justificantes"].config(text=str(self.contador["Justificante"]))
    def panel_docentes(self, parent):
        self.encabezado(parent, "Control Docentes")
        marco = tk.Frame(parent, bg="white")
        marco.pack(fill="both", expand=True, padx=15, pady=10)
        RBtn(marco, text="📂 Carga Masiva Docentes", bg=C_VERDE, fg="white", font=F_BTN, width=280, height=34, radius=17, command=lambda: self.mostrar("Carga Masiva")).pack(pady=(10,0))
        form = tk.Frame(marco, bg="white"); form.pack(fill="x", padx=10, pady=8)
        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)
        tk.Label(form, text="Fecha:", font=F_TXT_B, bg="white").grid(row=0, column=0, sticky="w")
        e_fecha = tk.Entry(form, font=F_TXT, bg="#eef3fa")
        e_fecha.grid(row=0, column=1, sticky="ew", padx=5, ipady=4)
        e_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        tk.Label(form, text="Nombre:", font=F_TXT_B, bg="white").grid(row=0, column=2, sticky="w", padx=(15, 0))
        e_nombre = tk.Entry(form, font=F_TXT, bg="#eef3fa")
        e_nombre.grid(row=0, column=3, sticky="ew", padx=5, ipady=4)
        tk.Label(form, text="Grupo:", font=F_TXT_B, bg="white").grid(row=1, column=2, sticky="w", padx=(15, 0))
        e_grupo = ttk.Combobox(form, values=["1°", "2°", "3°", "4°", "5°", "6°"], font=F_TXT)
        e_grupo.grid(row=1, column=3, sticky="ew", padx=5, ipady=3)
        e_grupo.current(0)
        cols = ("ID", "Nombre", "Grupo")
        tabla = ttk.Treeview(marco, columns=cols, show="headings", height=12)
        for col in cols:
            tabla.heading(col, text=col)
            tabla.column(col, width=130, anchor="center")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)
        def cargar():
            for i in tabla.get_children():
                tabla.delete(i)
            for r in query("SELECT id_docente, nombre, grupo FROM docente", fetch=True):
                tabla.insert("", "end", values=r)
        cargar()
        btns = tk.Frame(marco, bg="white")
        btns.pack(fill="x", padx=10, pady=8)
        def agregar():
            n = e_nombre.get().strip()
            if not n:
                messagebox.showwarning(TITULO, "Escribe el nombre del docente")
                return
            existe = query("SELECT nombre FROM docente WHERE nombre=%s", (n,), fetch=True)
            if existe:
                messagebox.showwarning(TITULO, "Ese docente ya existe")
                return
            nid = query("SELECT IFNULL(MAX(id_docente),0)+1 FROM docente", fetch=True)[0][0]
            query("INSERT INTO docente (id_docente, nombre, grupo) VALUES (%s,%s,%s)", (nid, n, e_grupo.get()))
            try:
                query("INSERT INTO usuario (nombre_usuario, contrasena) VALUES (%s,%s)", (n.lower(), "1234"))
            except:
                pass
            cargar()
            e_nombre.delete(0, tk.END)
            messagebox.showinfo(TITULO, "Docente agregado")
          
        def eliminar():
            sel = tabla.selection()
            if not sel:
                messagebox.showwarning("Selecciona", "Selecciona un docente")
                return
            did = tabla.item(sel[0], "values")[0]
            query("DELETE FROM docente WHERE id_docente=%s", (did,))
            tabla.delete(sel[0])
        
        RBtn(btns, text="Agregar Docente", bg=C_BTN2, fg="white", font=F_BTN, width=220, height=34, radius=17, command=agregar).pack(side="left", padx=5)
        RBtn(btns, text="Eliminar Docente", bg=C_BG2, fg="white", font=F_BTN, width=220, height=34, radius=17, command=eliminar).pack(side="left", padx=5)
        RBtn(btns, text="✏️ Editar Docente", bg="#e67e22", fg="white", font=F_BTN, width=220, height=34, radius=17, command=lambda: editar_doc()).pack(side="left", padx=5)
        def editar_doc():
            sel = tabla.selection()
            if not sel:
                messagebox.showwarning(TITULO, "Selecciona un docente para editar"); return
            vals = tabla.item(sel[0], "values")
            win = tk.Toplevel(self.root); win.title(TITULO); win.geometry("500x400"); win.configure(bg="white")
            tk.Label(win, text="Editar Docente", font=F_SUB, bg="white").pack(pady=10)
            tk.Label(win, text="Nombre:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_n = tk.Entry(win, font=F_TXT); e_n.pack(fill="x", padx=20, pady=5); e_n.insert(0, vals[1])
            tk.Label(win, text="Grupo:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_g = ttk.Combobox(win, values=["1°", "2°", "3°", "4°", "5°", "6°"], font=F_TXT)
            e_g.pack(fill="x", padx=20, pady=5); e_g.set(vals[2])
            def guardar_edit_doc():
                query("UPDATE docente SET nombre=%s, grupo=%s WHERE id_docente=%s", (e_n.get(), e_g.get(), vals[0]))
                cargar(); win.destroy()
                messagebox.showinfo(TITULO, "Docente actualizado")
            RBtn(win, text="Guardar Cambios", bg=C_BTN2, fg="white", font=F_BTN, width=260, height=34, radius=17, command=guardar_edit_doc).pack(pady=15)
    def panel_historial(self, parent):
        self.encabezado(parent, "Historial")
        main = tk.Frame(parent, bg=C_BG)
        main.pack(fill="both", expand=True, padx=15, pady=10)
        cuadro = tk.Frame(main, bg="white", bd=2, relief="solid")
        cuadro.pack(fill="x", pady=(0, 10), ipady=10)
        tk.Label(cuadro, text=" RESUMEN ", font=F_SUB, bg="white", fg=C_BG).pack(anchor="w", padx=15, pady=(10, 5))
        resumen = tk.Frame(cuadro, bg="white")
        resumen.pack(fill="x", padx=15, pady=5)
        for t, col in [("Asistencias", "#0a2a52"), ("Justificantes", "#1e5aa8"), ("Incidencias", "#122e55")]:
            f = tk.Frame(resumen, bg="#eef3fa", bd=1, relief="solid")
            f.pack(side="left", expand=True, fill="x", padx=5, ipady=5)
            tk.Label(f, text=t, font=F_TXT_B, bg="#eef3fa", fg=C_BG).pack()
            tk.Label(f, text="5", font=F_TXT, bg="#eef3fa", fg=col).pack()
        btns = tk.Frame(main, bg=C_BG)
        btns.pack(fill="x", pady=8)
        tabla_frame = tk.Frame(main, bg="white", bd=2, relief="solid")
        tabla_frame.pack(fill="both", expand=True, pady=10)
        tk.Label(tabla_frame, text=" Registros", font=F_SUB, bg="white", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=8)
        cols = ("Alumno", "Tipo", "Detalle", "Fecha/Hora")
        self.tabla_hist = ttk.Treeview(tabla_frame, columns=cols, show="headings", height=15)
        for col in cols:
            self.tabla_hist.heading(col, text=col)
            self.tabla_hist.column(col, width=140, anchor="center")
        self.tabla_hist.column("Detalle", width=250)
        self.tabla_hist.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        def mostrar(tipo):
            for item in self.tabla_hist.get_children():
                self.tabla_hist.delete(item)
            if tipo == "Asistencias":
                if self.rol == "Docente":
                    for r in query("SELECT detalle, tipo, fecha_hora FROM asistencia WHERE detalle LIKE %s", (f"%{self.grupo}%",), fetch=True):
                        self.tabla_hist.insert("", "end", values=(r[0], r[1], "-", r[2]))
            elif tipo == "Justificantes":
                for r in query("SELECT motivo, imagen, fecha FROM justificante", fetch=True):
                    self.tabla_hist.insert("", "end", values=(r[0], "Justificante", r[1], r[2]))
            else:
                for r in query("SELECT descripcion, tipo, fecha FROM incidencia", fetch=True):
                    self.tabla_hist.insert("", "end", values=(r[0], r[1], "-", r[2]))
                    return
                for r in query("SELECT detalle, tipo, fecha_hora FROM asistencia", fetch=True):
                    self.tabla_hist.insert("", "end", values=(r[0], r[1], "-", r[2]))
        RBtn(btns, text=" Asistencias", bg="#0a2a52", fg="white", font=F_BTN, width=150, height=32, radius=16, command=lambda: mostrar("Asistencias")).pack(side="left", padx=4)
        RBtn(btns, text=" Justificantes", bg="#1e5aa8", fg="white", font=F_BTN, width=150, height=32, radius=16, command=lambda: mostrar("Justificantes")).pack(side="left", padx=4)
        RBtn(btns, text=" Incidencias", bg="#122e55", fg="white", font=F_BTN, width=150, height=32, radius=16, command=lambda: mostrar("Incidencias")).pack(side="left", padx=4)
        RBtn(btns, text="📄 PDF", bg=C_BTN2, fg="white", font=F_BTN, width=120, height=32, radius=16, command=descargar_pdf).pack(side="left", padx=4)
        mostrar("Asistencias")

    def panel_citatorio(self, parent):
        self.encabezado(parent, "Carta Compromiso de Acompañamiento Escolar")
        canvas = tk.Canvas(parent, bg="white", highlightthickness=0)
        scroll = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        scroll_frame = tk.Frame(canvas, bg="white")
        ventana = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(ventana, width=e.width))
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        marco = tk.Frame(scroll_frame, bg="white"); marco.pack(fill="both", expand=True, padx=15, pady=10)
        form = tk.Frame(marco, bg="#eef3fa", bd=1, relief="solid"); form.pack(fill="x", padx=10, pady=10)
        form.grid_columnconfigure(1, weight=1); form.grid_columnconfigure(3, weight=1)
        tk.Label(form, text="Alumno:", font=F_TXT_B, bg="#eef3fa").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        c_alu = ttk.Combobox(form, values=self.alumnos, font=F_TXT); c_alu.grid(row=0, column=1, sticky="ew", padx=5, ipady=4); c_alu.current(0)
        tk.Label(form, text="Tutor/a (C.):", font=F_TXT_B, bg="#eef3fa").grid(row=0, column=2, sticky="w", padx=10, pady=8)
        e_tutor = tk.Entry(form, font=F_TXT, bg="white"); e_tutor.grid(row=0, column=3, sticky="ew", padx=5, ipady=4)
        tk.Label(form, text="Grado:", font=F_TXT_B, bg="#eef3fa").grid(row=1, column=0, sticky="w", padx=10, pady=8)
        c_grado = ttk.Combobox(form, values=["1°","2°","3°","4°","5°","6°"], font=F_TXT); c_grado.grid(row=1, column=1, sticky="ew", padx=5, ipady=3); c_grado.current(0)
        tk.Label(form, text="Grupo:", font=F_TXT_B, bg="#eef3fa").grid(row=1, column=2, sticky="w", padx=10, pady=8)
        c_grupo = ttk.Combobox(form, values=["A","B","C","D","E","F"], font=F_TXT); c_grupo.grid(row=1, column=3, sticky="ew", padx=5, ipady=3); c_grupo.current(0)
        tk.Label(form, text="Lugar y fecha:", font=F_TXT_B, bg="#eef3fa").grid(row=2, column=0, sticky="w", padx=10, pady=8)
        e_fecha = DateEntry(form, font=F_TXT, bg="white", date_pattern="dd/mm/yyyy"); e_fecha.grid(row=2, column=1, sticky="ew", padx=5, ipady=4)
        tk.Label(form, text="Parentesco:", font=F_TXT_B, bg="#eef3fa").grid(row=2, column=2, sticky="w", padx=10, pady=8)
        c_parent = ttk.Combobox(form, values=["Madre","Padre","Tutor/a"], font=F_TXT); c_parent.grid(row=2, column=3, sticky="ew", padx=5, ipady=3); c_parent.current(0)
        tk.Label(form, text="Situación detectada:", font=F_TXT_B, bg="#eef3fa").grid(row=3, column=0, sticky="nw", padx=10, pady=8)
        checks_frame = tk.Frame(form, bg="#eef3fa"); checks_frame.grid(row=3, column=1, columnspan=3, sticky="w", padx=5, pady=5)
        v1, v2, v3, v4 = tk.BooleanVar(), tk.BooleanVar(), tk.BooleanVar(), tk.BooleanVar()
        tk.Checkbutton(checks_frame, text="Inasistencias frecuentes", variable=v1, bg="#eef3fa", font=F_TXT).pack(anchor="w")
        tk.Checkbutton(checks_frame, text="Retardos ", variable=v2, bg="#eef3fa", font=F_TXT).pack(anchor="w")
        tk.Checkbutton(checks_frame, text="Incidencia de conducta", variable=v3, bg="#eef3fa", font=F_TXT).pack(anchor="w")
        tk.Checkbutton(checks_frame, text="Situación de salud o seguimiento especial", variable=v4, bg="#eef3fa", font=F_TXT).pack(anchor="w")
        tk.Label(form, text="Detalles:", font=F_TXT_B, bg="#eef3fa").grid(row=4, column=0, sticky="nw", padx=10, pady=8)
        txt_obs = tk.Text(form, height=3, font=F_TXT, bg="white"); txt_obs.grid(row=4, column=1, columnspan=3, sticky="ew", padx=5, pady=8)
        alertas, conteo = revisar_alertas(self.grupo if self.rol == "Docente" else None)
        if alertas:
            tk.Label(marco, text="⚠ Candidatos a carta por 3+ faltas: " + ", ".join([a.split(" tiene")[0].replace("⚠ ", "") for a in alertas]), font=F_TXT_B, bg="#fff3cd", fg="#856404", anchor="w").pack(fill="x", padx=10, pady=5)
        tabla = ttk.Treeview(marco, columns=("Alumno","Tutor","Grado","Grupo","Fecha","Situación"), show="headings", height=8)
        tabla.heading("Alumno", text="Alumno"); tabla.column("Alumno", width=150, anchor="center")
        tabla.heading("Tutor", text="Tutor"); tabla.column("Tutor", width=150, anchor="center")
        tabla.heading("Grado", text="Grado"); tabla.column("Grado", width=70, anchor="center")
        tabla.heading("Grupo", text="Grupo"); tabla.column("Grupo", width=70, anchor="center")
        tabla.heading("Fecha", text="Fecha"); tabla.column("Fecha", width=100, anchor="center")
        tabla.heading("Situación", text="Situación"); tabla.column("Situación", width=200, anchor="center")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)
        def get_situacion():
            s=[]
            if v1.get(): s.append("Inasistencias frecuentes")
            if v2.get(): s.append("Retardos reiterados")
            if v3.get(): s.append("Incidencia de convivencia / conducta")
            if v4.get(): s.append("Situación de salud o seguimiento especial")
            return ", ".join(s) if s else "Sin especificar"
        def cargar():
            for i in tabla.get_children(): tabla.delete(i)
            for r in query("SELECT detalles, motivo, fecha_cita, hora FROM itinerario", fetch=True):
                detalles, situ, fecha, gradogrupo = r
                try:
                    partes = [p.strip() for p in detalles.split("|")]
                    alumno = partes[0]
                    tutor = partes[1].replace("Tutor:", "").strip() if len(partes) > 1 else ""
                    gg = partes[2].replace("Grupo", "").strip() if len(partes) > 2 else gradogrupo
                    grado = gg.split()[0] if gg.split() else ""
                    grupo = gg.split()[1] if len(gg.split()) > 1 else ""
                except:
                    alumno, tutor, grado, grupo = detalles, "", "", ""
                tabla.insert("", "end", values=(alumno, tutor, grado, grupo, fecha, situ))
        cargar()
        def agregar():
            if not e_tutor.get().strip(): messagebox.showwarning(TITULO, "Pon el nombre del tutor/a"); return
            nid = query("SELECT IFNULL(MAX(id_itinerario),0)+1 FROM itinerario", fetch=True)[0][0]
            detalles = f"{c_alu.get()} | Tutor: {e_tutor.get()} ({c_parent.get()}) | {c_grado.get()} Grupo {c_grupo.get()} | Situación: {get_situacion()} | {txt_obs.get('1.0','end').strip()}"
            query("INSERT INTO itinerario (id_itinerario, motivo, fecha_cita, hora, detalles) VALUES (%s,%s,%s,%s,%s)", (nid, get_situacion(), e_fecha.get(), f"{c_grado.get()} {c_grupo.get()}", detalles))
            cargar(); e_tutor.delete(0, tk.END); txt_obs.delete("1.0","end")
            messagebox.showinfo(TITULO, "Carta compromiso guardada")
        def imprimir_carta():
            sel = tabla.selection()
            if not sel: messagebox.showwarning(TITULO, "Selecciona una carta para imprimir"); return
            vals = tabla.item(sel[0], "values")
            alumno = vals[0]
            tutor = vals[1]
            grado = vals[2]
            grupo = vals[3]
            fecha = vals[4]
            situ = vals[5]
            try:
                fila = query("SELECT detalles FROM itinerario WHERE fecha_cita=%s AND detalles LIKE %s", (fecha, f"%{alumno}%"), fetch=True)
                detalles_full = fila[0][0] if fila else ""
                detalles_cortos = detalles_full.split("|")[-1].strip() if detalles_full.count("|") >= 4 else detalles_full
            except:
                detalles_cortos = ""
            def chk(txt): return "☒" if txt in situ else "☐"
            import tempfile, os, webbrowser
            html = f"""
            <html><head><meta charset='utf-8'><style>
            body{{font-family:Arial; padding:50px 60px; line-height:1.6; font-size:15px}} h2{{text-align:center}} .center{{text-align:center}} .firmas{{display:flex; justify-content:space-between; margin-top:80px}} .firma{{text-align:center; width:45%; border-top:1px solid #000; padding-top:5px}}
            </style></head><body>
            <h2>CARTA COMPROMISO</h2>
            <p class='center'><i>Escuela Primaria Nezahualcóyotl — Seguimiento de Asistencia y Bienestar Escolar</i></p>
            <p>Lugar y fecha: {fecha}</p>
            <p>Quien suscribe, C. <b>{tutor}</b>, en mi carácter de madre / padre / tutor/a del alumno/a <b>{alumno}</b>, cursante del <b>{grado} Grupo {grupo}</b>, reconozco haber sido informado(a) sobre la situación detectada en el seguimiento escolar relacionada con:</p>
            <p>[{chk("Inasistencias")}] Inasistencias frecuentes<br>[{chk("Retardos")}] Retardos <br>[{chk("convivencia")}] Incidencia de conducta<br>[{chk("salud")}] Situación de salud o seguimiento especial</p>
            <p><b>Detalles:</b> {detalles_cortos}</p>
            <p><b>Compromisos de la familia / tutor(a):</b></p>
            <ol><li>Favorecer la puntualidad y asistencia regular del alumno/a, notificando oportunamente a la escuela cuando existan motivos de salud, traslado u otra eventualidad.</li>
            <li>Dar seguimiento en casa a las indicaciones, tareas o apoyos acordados con el docente para que el alumno/a no pierda continuidad en sus clases.</li>
            <li>Mantener comunicación respetuosa y constante con el docente y, en su caso, con la dirección escolar.</li></ol>
            <p><b>Compromisos de la escuela / seguimiento:</b></p>
            <ol><li>Registrar y dar seguimiento oportuno a la asistencia y evolución del alumno/a.</li>
            <li>Orientar a la familia sobre las medidas de apoyo académico o de atención escolar que correspondan dentro de las posibilidades institucionales.</li></ol>
            <p>Leído el presente documento y de común acuerdo, firmamos de conformidad:</p>
            <div class='firmas'><div class='firma'>Nombre y firma de madre, padre o tutor/a</div><div class='firma'>Nombre y firma del docente / autoridad escolar</div></div>
            <script>window.onload=function(){{window.print()}}</script>
            </body></html>
            """
            ruta = os.path.join(tempfile.gettempdir(), "carta_compromiso.html")
            with open(ruta, "w", encoding="utf-8") as f: f.write(html)
            webbrowser.open(ruta)  
        btns = tk.Frame(marco, bg="white"); btns.pack(pady=10)
        RBtn(btns, text="Crear Carta Compromiso", bg=C_BTN2, fg="white", font=F_BTN, width=220, height=34, radius=17, command=agregar).pack(side="left", padx=5)
        RBtn(btns, text="🖨️ Imprimir Carta", bg="#27ae60", fg="white", font=F_BTN, width=180, height=34, radius=17, command=imprimir_carta).pack(side="left", padx=5)
        RBtn(btns, text="🗑️ Eliminar", bg=C_ROJO, fg="white", font=F_BTN, width=150, height=34, radius=17, command=lambda: (query("DELETE FROM itinerario WHERE fecha_cita=%s AND detalles LIKE %s", (tabla.item(tabla.selection()[0],"values")[4], f"%{tabla.item(tabla.selection()[0],'values')[0]}%")) if tabla.selection() else messagebox.showwarning(TITULO,"Selecciona una carta"), cargar())).pack(side="left", padx=5)
    def panel_avisos_director(self, parent):
        self.encabezado(parent, "Avisos")
        self.f_crear = tk.Frame(parent, bg="white")
        self.f_crear.pack(fill="both", expand=True, padx=15, pady=10)
        header = tk.Frame(self.f_crear, bg=C_SIDE)
        header.pack(fill="x")
        tk.Label(header, text="  CREAR NUEVO AVISO", font=F_SUB, bg=C_SIDE, fg="white", padx=12, pady=10).pack(side="left")
        form = tk.Frame(self.f_crear, bg="white")
        form.pack(fill="x", padx=12, pady=10)
        form.grid_columnconfigure(1, weight=1)
        tk.Label(form, text="Dirigido a:", font=F_TXT_B, bg="white").grid(row=0, column=0, sticky="w", pady=4)
        self.c_destino = ttk.Combobox(form, values=["Todos los docentes", "Grupo 1", "Grupo 2","Grupo 4", "Grupo 5", "Grupo 6", "Padres"], font=F_TXT)
        self.c_destino.grid(row=0, column=1, sticky="ew", padx=8, ipady=3)
        self.c_destino.current(0)
        tk.Label(form, text="Asunto:", font=F_TXT_B, bg="white").grid(row=1, column=0, sticky="w", pady=4)
        self.e_asunto = tk.Entry(form, font=F_TXT, bg="#eef3fa")
        self.e_asunto.grid(row=1, column=1, sticky="ew", padx=8, ipady=4)
        tk.Label(form, text="Mensaje:", font=F_TXT_B, bg="white").grid(row=2, column=0, sticky="nw", pady=4)
        self.txt_aviso = tk.Text(form, height=4, font=F_TXT, bg="#eef3fa")
        self.txt_aviso.grid(row=2, column=1, sticky="ew", padx=8, pady=4)
        tabla_frame = tk.Frame(self.f_crear, bg="white", bd=1, relief="solid")
        tabla_frame.pack(fill="both", expand=True, padx=12, pady=10)
        tk.Label(tabla_frame, text="  Historial de avisos", font=F_SUB, bg="white", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=8)
        cols = ("ID", "Dirigido", "Asunto", "Mensaje", "Fecha")
        self.tabla_avisos = ttk.Treeview(tabla_frame, columns=cols, show="headings", height=10)
        for col in cols:
            self.tabla_avisos.heading(col, text=col)
            self.tabla_avisos.column(col, width=120, anchor="center")
        self.tabla_avisos.column("Mensaje", width=250)
        self.tabla_avisos.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        def cargar():
            for i in self.tabla_avisos.get_children():
                self.tabla_avisos.delete(i)
            for r in query("SELECT id_aviso, destinatario, asunto, mensaje, fecha FROM aviso", fetch=True):
                self.tabla_avisos.insert("", "end", values=r)
        cargar()
        def crear_aviso():
            asunto = self.e_asunto.get().strip()
            msg = self.txt_aviso.get("1.0", "end").strip()
            if not asunto or not msg:
                messagebox.showwarning("Falta", "Pon asunto y mensaje")
                return
            nid = query("SELECT IFNULL(MAX(id_aviso),0)+1 FROM aviso", fetch=True)[0][0]
            query("INSERT INTO aviso (id_aviso, destinatario, asunto, mensaje, fecha) VALUES (%s,%s,%s,%s,%s)", (nid, self.c_destino.get(), asunto, msg, datetime.now().strftime("%d/%m/%Y %H:%M")))
            cargar()
            self.e_asunto.delete(0, tk.END)
            self.txt_aviso.delete("1.0", "end")
        def eliminar_aviso():
            sel = self.tabla_avisos.selection()
            if not sel:
                messagebox.showwarning("Selecciona", "Selecciona un aviso")
                return
            aid = self.tabla_avisos.item(sel[0], "values")[0]
            query("DELETE FROM aviso WHERE id_aviso=%s", (aid,))
            self.tabla_avisos.delete(sel[0])
        btns_aviso = tk.Frame(form, bg="white")
        btns_aviso.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)
        RBtn(btns_aviso, text="Publicar Aviso", bg=C_BTN2, fg="white", font=F_BTN, width=220, height=34, radius=17, command=crear_aviso).pack(side="left", padx=5)
        RBtn(btns_aviso, text="Eliminar Aviso", bg=C_BG2, fg="white", font=F_BTN, width=220, height=34, radius=17, command=eliminar_aviso).pack(side="left", padx=5)
    def panel_asistencias(self, parent):
        self.encabezado(parent, "Asistencias")
        marco = tk.Frame(parent, bg="white"); marco.pack(fill="both", expand=True, padx=15, pady=10)
        top = tk.Frame(marco, bg="#e8eef7"); top.pack(fill="x", padx=10, pady=10)
        self.lbl_hora = tk.Label(top, text="", font=F_SUB, bg="#e8eef7", fg=C_BG); self.lbl_hora.pack(side="left", padx=10, pady=10)
        fila_fecha = tk.Frame(marco, bg="white"); fila_fecha.pack(fill="x", padx=10, pady=10)
        tk.Label(fila_fecha, text=f"{self.grupo} | Fecha:", font=F_TXT_B, bg="white").pack(side="left", padx=5)
        self.e_fecha = DateEntry(fila_fecha, font=F_TXT, bg="#eef3fa", width=15, date_pattern="dd/mm/yyyy", background="#1a3a5e", foreground="white")
        self.e_fecha.pack(side="left", padx=5)
        tk.Label(fila_fecha, text="Hora:", font=F_TXT_B, bg="white").pack(side="left", padx=5)
        self.e_hora = tk.Entry(fila_fecha, font=F_TXT, bg="#eef3fa", width=8); self.e_hora.pack(side="left", padx=5)
        self.e_hora.insert(0, datetime.now().strftime("%H:%M"))
        cont = tk.Frame(marco, bg="white"); cont.pack(fill="both", expand=True)
        canvas = tk.Canvas(cont, bg="white", highlightthickness=0); sb = ttk.Scrollbar(cont, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg="white"); inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw"); canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        for alumno in self.alumnos:
            row = tk.Frame(inner, bg="#f2f6fa", bd=1, relief="solid"); row.pack(fill="x", pady=8, ipady=14, padx=10)
            tk.Label(row, text=alumno, font=("Segoe UI", 13, "bold"), bg="#f2f6fa", fg=C_BG, width=22, anchor="w").pack(side="left", padx=15)
            lbl = tk.Label(row, text="Sin marcar", font=("Segoe UI", 11), bg="#f2f6fa", fg="gray", width=18); lbl.pack(side="left")
            def marcar(a, e, l):
                l.config(text=e, fg=C_SIDE, font=F_TXT_B)
                fecha_sel = self.e_fecha.get().strip() + " " + self.e_hora.get().strip()
                nid = query("SELECT IFNULL(MAX(id_registro),0)+1 FROM asistencia", fetch=True)[0][0]
                query("INSERT INTO asistencia (id_registro, tipo, fecha_hora, detalle) VALUES (%s,%s,%s,%s)", (nid, e, fecha_sel, f"{a} - {self.grupo} - {e}"))
                self.contador[e] += 1; self.actualizar_cards_doc()
                if e == "Falta":
                    alertas, conteo = revisar_alertas(self.grupo if self.rol == "Docente" else None)
                    for al in alertas:
                        if a in al: messagebox.showwarning(TITULO, f"{a} ya tiene 3 o más faltas.\nSe debe citar a sus padres.")
            btns = tk.Frame(row, bg="#f2f6fa"); btns.pack(side="right", padx=15)
            for txt in ["Asistencia", "Retardo", "Falta", "Justificante"]:
                RBtn(btns, text=txt, bg=C_BTN, fg="white", font=("Segoe UI", 11, "bold"), width=130, height=30, radius=15, command=lambda a=alumno, e=txt, l=lbl: marcar(a, e, l)).pack(side="left", padx=4)
        RBtn(marco, text="Guardar Asistencias", bg="#1d5aa8", fg="white", font=("Segoe UI", 12, "bold"), width=300, height=34, radius=17, command=lambda: messagebox.showinfo(TITULO, "Asistencias guardadas en la base de datos")).pack(pady=10)
        RBtn(marco, text="📄 Descargar Reporte PDF", bg=C_BTN2, fg="white", font=("Segoe UI", 12, "bold"), width=300, height=34, radius=17, command=descargar_pdf).pack(pady=5)
    def panel_alumnos_pro(self, parent):
        self.encabezado(parent, "Agregar Alumnos ")
        marco = tk.Frame(parent, bg="white")
        marco.pack(fill="both", expand=True, padx=15, pady=10)
        RBtn(marco, text="📂 Carga Masiva Alumnos", bg=C_VERDE, fg="white", font=F_BTN, width=300, height=34, radius=17, command=lambda: self.mostrar("Carga Masiva")).pack(pady=(10,0))
        form = tk.Frame(marco, bg="#eef3fa", bd=1, relief="solid"); form.pack(fill="x", padx=10, pady=10)
        form.grid_columnconfigure(1, weight=1); form.grid_columnconfigure(3, weight=1)
        tk.Label(form, text="Nombre:", font=F_TXT_B, bg="#eef3fa").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        e_nombre = tk.Entry(form, font=F_TXT, bg="white"); e_nombre.grid(row=0, column=1, sticky="ew", padx=5, ipady=6)
        tk.Label(form, text="Fecha:", font=F_TXT_B, bg="#eef3fa").grid(row=0, column=2, sticky="w", padx=10, pady=8)
        e_fecha_alu = DateEntry(form, font=F_TXT, bg="white", date_pattern="dd/mm/yyyy"); e_fecha_alu.grid(row=0, column=3, sticky="ew", padx=5, ipady=6)
        tk.Label(form, text="Grupo:", font=F_TXT_B, bg="#eef3fa").grid(row=1, column=0, sticky="w", padx=10, pady=8)
        e_grupo = ttk.Combobox(form, values=["1°", "2°", "3°", "4°", "5°", "6°"], font=F_TXT)
        e_grupo.grid(row=1, column=1, sticky="ew", padx=5, ipady=4); e_grupo.current(0)
        tk.Label(form, text="Tutor:", font=F_TXT_B, bg="#eef3fa").grid(row=1, column=2, sticky="w", padx=10, pady=8)
        e_tutor = tk.Entry(form, font=F_TXT, bg="white"); e_tutor.grid(row=1, column=3, sticky="ew", padx=5, ipady=6)
        tabla = ttk.Treeview(marco, columns=("ID", "Nombre", "Fecha", "Grupo", "Tutor"), show="headings", height=12)
        for col in ("ID", "Nombre", "Fecha", "Grupo", "Tutor"): tabla.heading(col, text=col); tabla.column(col, width=140, anchor="center")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)
        def cargar():
            for i in tabla.get_children():
                tabla.delete(i)
            for r in query("SELECT id_alumno, nombre, grupo, tutor FROM alumno", fetch=True):
                tabla.insert("", "end", values=(r[0], r[1], "", r[2], r[3]))
        cargar()
        btns = tk.Frame(marco, bg="white"); btns.pack(fill="x", padx=10, pady=8)
        def agregar():
            n = e_nombre.get().strip()
            if not n:
                messagebox.showwarning(TITULO, "Pon nombre"); return
            existe = query("SELECT nombre FROM alumno WHERE nombre=%s", (n,), fetch=True)
            if existe:
                messagebox.showwarning(TITULO, "Ese alumno ya existe"); return
            if not e_tutor.get().strip():
                messagebox.showwarning(TITULO, "Pon el tutor"); return
            nid = query("SELECT IFNULL(MAX(id_alumno),0)+1 FROM alumno", fetch=True)[0][0]
            query("INSERT INTO alumno (id_alumno, nombre, grupo, tutor) VALUES (%s,%s,%s,%s)", (nid, n, e_grupo.get(), e_tutor.get()))
            tabla.insert("", "end", values=(nid, n, e_fecha_alu.get(), e_grupo.get(), e_tutor.get()))
            e_nombre.delete(0, tk.END); e_tutor.delete(0, tk.END)
        def baja():
            sel = tabla.selection()
            if not sel: messagebox.showwarning(TITULO, "Selecciona un alumno"); return
            if messagebox.askyesno(TITULO, "¿Dar de baja?"):
                aid = tabla.item(sel[0], "values")[0]
                query("DELETE FROM alumno WHERE id_alumno=%s", (aid,)); tabla.delete(sel[0])
        RBtn(btns, text=" Añadir Alumno", bg=C_BTN2, fg="white", font=F_BTN_MENU, width=220, height=34, radius=17, command=agregar).pack(side="left", padx=5)
        RBtn(btns, text=" Dar de Baja", bg=C_BG2, fg="white", font=F_BTN_MENU, width=220, height=34, radius=17, command=baja).pack(side="left", padx=5)
        RBtn(btns, text="✏️ Editar Alumno", bg="#e67e22", fg="white", font=F_BTN_MENU, width=220, height=34, radius=17, command=lambda: editar_alu()).pack(side="left", padx=5)
        def editar_alu():
            sel = tabla.selection()
            if not sel:
                messagebox.showwarning(TITULO, "Selecciona un alumno para editar"); return
            vals = tabla.item(sel[0], "values")
            win = tk.Toplevel(self.root); win.title(TITULO); win.geometry("500x400"); win.configure(bg="white")
            tk.Label(win, text="Editar Alumno", font=F_SUB, bg="white").pack(pady=10)
            tk.Label(win, text="Nombre:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_n = tk.Entry(win, font=F_TXT); e_n.pack(fill="x", padx=20, pady=5); e_n.insert(0, vals[1])
            tk.Label(win, text="Grupo:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_g = ttk.Combobox(win, values=["1°", "2°", "3°", "4°", "5°", "6°"], font=F_TXT)
            e_g.pack(fill="x", padx=20, pady=5); e_g.set(vals[3])
            tk.Label(win, text="Tutor:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_t = tk.Entry(win, font=F_TXT); e_t.pack(fill="x", padx=20, pady=5); e_t.insert(0, vals[4])
            def guardar_edit_alu():
                query("UPDATE alumno SET nombre=%s, grupo=%s, tutor=%s WHERE id_alumno=%s", (e_n.get(), e_g.get(), e_t.get(), vals[0]))
                cargar(); win.destroy()
                messagebox.showinfo(TITULO, "Alumno actualizado")
            RBtn(win, text="Guardar Cambios", bg=C_BTN2, fg="white", font=F_BTN, width=260, height=34, radius=17, command=guardar_edit_alu).pack(pady=15)
    def panel_incidencias(self, parent):
        self.encabezado(parent, "Incidencias")
        marco = tk.Frame(parent, bg="white"); marco.pack(fill="both", expand=True, padx=15, pady=10)
        f1 = tk.Frame(marco, bg="#eef3fa", bd=1, relief="solid"); f1.pack(fill="x", padx=10, pady=10)
        tk.Label(f1, text="Situación / Descripción:", font=F_TXT_B, bg="#eef3fa", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=(10, 2))
        c_alu = ttk.Combobox(f1, values=self.alumnos, font=F_TXT, state="readonly"); c_alu.pack(fill="x", padx=10, pady=5, ipady=4); c_alu.current(0)
        var = tk.StringVar(value="Leve")
        fr = tk.Frame(f1, bg="#eef3fa"); fr.pack(fill="x", padx=10, pady=5)
        tk.Radiobutton(fr, text="Leve", variable=var, value="Leve", bg="#eef3fa").pack(side="left")
        tk.Radiobutton(fr, text="Grave", variable=var, value="Grave", bg="#eef3fa", fg=C_SIDE, font=F_TXT_B).pack(side="left")
        txt = tk.Text(f1, height=3, font=F_TXT, bg="white"); txt.pack(fill="x", padx=10, pady=8)
        fila_inc = tk.Frame(f1, bg="#eef3fa"); fila_inc.pack(fill="x", padx=10, pady=5)
        tk.Label(fila_inc, text="Fecha de incidencia:", font=F_TXT_B, bg="#eef3fa").pack(side="left", padx=5)
        e_fecha_inc = DateEntry(fila_inc, font=F_TXT, bg="white", date_pattern="dd/mm/yyyy", width=15); e_fecha_inc.pack(side="left", padx=5)
        tk.Label(fila_inc, text="Hora:", font=F_TXT_B, bg="#eef3fa").pack(side="left", padx=5)
        e_hora_inc = tk.Entry(fila_inc, font=F_TXT, bg="white", width=8); e_hora_inc.pack(side="left", padx=5); e_hora_inc.insert(0, datetime.now().strftime("%H:%M"))
        btn_f = tk.Frame(f1, bg="#eef3fa"); btn_f.pack(fill="x", padx=10, pady=5)
        f2 = tk.Frame(marco, bg="white", bd=1, relief="solid"); f2.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(f2, text="Incidencias", font=F_SUB, bg="white", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=8)
        cols = ("ID", "Alumno", "Tipo", "Descripción", "Fecha")
        tabla = ttk.Treeview(f2, columns=cols, show="headings", height=8)
        for col in cols: tabla.heading(col, text=col); tabla.column(col, width=130, anchor="center")
        tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        def cargar():
            for i in tabla.get_children(): tabla.delete(i)
            if self.rol == "Docente":
                filas = query("SELECT id_incidencia, descripcion, tipo, fecha FROM incidencia WHERE descripcion LIKE %s", (f"%{self.grupo}%",), fetch=True)
            else:
                filas = query("SELECT id_incidencia, descripcion, tipo, fecha FROM incidencia", fetch=True)
            for r in filas:
                partes = r[1].split(" - ")
                alumno = partes[0] if len(partes) > 0 else r[1]
                descrip = partes[2] if len(partes) > 2 else r[1]
                tabla.insert("", "end", values=(r[0], alumno, r[2], descrip, r[3]))
        def guardar():
            causa = txt.get("1.0", "end").strip()
            if not causa: return
            fecha = e_fecha_inc.get().strip() + " " + e_hora_inc.get().strip()
            nid = query("SELECT IFNULL(MAX(id_incidencia),0)+1 FROM incidencia", fetch=True)[0][0]
            detalle_incid = f"{c_alu.get()} - {self.grupo} - {causa}"
            query("INSERT INTO incidencia (id_incidencia, tipo, descripcion, fecha) VALUES (%s,%s,%s,%s)", (nid, var.get(), detalle_incid, fecha))
            cargar(); txt.delete("1.0", "end")
        def eliminar_inc():
            sel = tabla.selection()
            if not sel: messagebox.showwarning(TITULO, "Selecciona una incidencia"); return
            iid = tabla.item(sel[0], "values")[0]
            if messagebox.askyesno(TITULO, "¿Eliminar esta incidencia?"):
                query("DELETE FROM incidencia WHERE id_incidencia=%s", (iid,)); tabla.delete(sel[0])
        def editar_inc():
            sel = tabla.selection()
            if not sel: messagebox.showwarning(TITULO, "Selecciona una incidencia para editar"); return
            vals = tabla.item(sel[0], "values")
            iid, desc_old, tipo_old, fecha_old = vals[0], vals[3], vals[2], vals[4]
            alumno_old = vals[1]
            win = tk.Toplevel(self.root); win.title(TITULO); win.geometry("500x400"); win.configure(bg="white")
            tk.Label(win, text="Editar Incidencia", font=F_SUB, bg="white").pack(pady=10)
            tk.Label(win, text="Tipo:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_tipo = ttk.Combobox(win, values=["Leve", "Grave"], font=F_TXT); e_tipo.pack(fill="x", padx=20, pady=5); e_tipo.set(tipo_old)
            tk.Label(win, text="Descripción:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_desc = tk.Text(win, height=4, font=F_TXT); e_desc.pack(fill="x", padx=20, pady=5); e_desc.insert("1.0", desc_old)
            tk.Label(win, text="Fecha:", font=F_TXT_B, bg="white").pack(anchor="w", padx=20)
            e_f = tk.Entry(win, font=F_TXT); e_f.pack(fill="x", padx=20, pady=5); e_f.insert(0, fecha_old)
            def guardar_edit():
                nuevo_desc = e_desc.get("1.0", "end").strip()
                nuevo_detalle = f"{alumno_old} - {self.grupo} - {nuevo_desc}"
                query("UPDATE incidencia SET tipo=%s, descripcion=%s, fecha=%s WHERE id_incidencia=%s", (e_tipo.get(), nuevo_detalle, e_f.get(), iid))
                cargar(); win.destroy()
                messagebox.showinfo(TITULO, "Incidencia actualizada")
            RBtn(win, text="Guardar Cambios", bg=C_BTN2, fg="white", font=F_BTN, width=260, height=34, radius=17, command=guardar_edit).pack(pady=15)
        RBtn(btn_f, text="Enviar Incidencia", bg=C_SIDE, fg="white", font=F_BTN, width=220, height=34, radius=17, command=guardar).pack(side="left", padx=5, pady=4)
        RBtn(btn_f, text="✏️ Editar", bg="#e67e22", fg="white", font=F_BTN, width=150, height=34, radius=17, command=editar_inc).pack(side="left", padx=5, pady=4)
        RBtn(btn_f, text="🗑️ Eliminar", bg=C_ROJO, fg="white", font=F_BTN, width=150, height=34, radius=17, command=eliminar_inc).pack(side="left", padx=5, pady=4)
    def panel_justificante(self, parent):
        self.encabezado(parent, "Justificantes")
        marco = tk.Frame(parent, bg="white")
        marco.pack(fill="both", expand=True, padx=15, pady=10)
        f1 = tk.Frame(marco, bg="#eef3fa", bd=1, relief="solid")
        f1.pack(fill="x", padx=10, pady=10)
        tk.Label(f1, text="Situación / Motivo del justificante:", font=F_TXT_B, bg="#eef3fa", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=(10, 2))
        c_alu = ttk.Combobox(f1, values=self.alumnos, font=F_TXT)
        c_alu.pack(fill="x", padx=10, pady=5, ipady=4)
        c_alu.current(0)
        txt = tk.Text(f1, height=3, font=F_TXT, bg="white")
        txt.pack(fill="x", padx=10, pady=8)
        self.lbl_ruta = tk.Label(f1, text="Sin imagen", font=("Segoe UI", 9, "italic"), bg="#eef3fa", fg="gray", anchor="w")
        self.lbl_ruta.pack(fill="x", padx=10)
        btns = tk.Frame(f1, bg="#eef3fa")
        btns.pack(fill="x", padx=10, pady=8)
        f2 = tk.Frame(marco, bg="white", bd=1, relief="solid")
        f2.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(f2, text=" Justificantes ", font=F_SUB, bg="white", fg=C_BG, anchor="w").pack(fill="x", padx=10, pady=8)
        cols = ("ID", "Alumno", "Motivo", "Imagen", "Fecha")
        tabla = ttk.Treeview(f2, columns=cols, show="headings", height=7)
        for col in cols:
            tabla.heading(col, text=col)
            tabla.column(col, width=120, anchor="center")
        tabla.column("Motivo", width=200)
        tabla.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        def cargar():
            for i in tabla.get_children():
                tabla.delete(i)
            if self.rol == "Docente":
                filas = query("SELECT id_justificante, motivo, imagen, fecha FROM justificante WHERE motivo LIKE %s", (f"%{self.grupo}%",), fetch=True)
            else:
                filas = query("SELECT id_justificante, motivo, imagen, fecha FROM justificante", fetch=True)
            for r in filas:
                partes = r[1].split(" - ")
                alumno = partes[0] if len(partes) > 0 else r[1]
                motivo = partes[2] if len(partes) > 2 else r[1]
                tabla.insert("", "end", values=(r[0], alumno, motivo, r[2], r[3]))
        cargar()
        def abrir():
            ruta = filedialog.askopenfilename(filetypes=[("Imagen", "*.jpg *.png *.jpeg")])
            if ruta:
                if os.path.getsize(ruta) > 2 * 1024 * 1024:
                    messagebox.showwarning(TITULO, "La imagen pesa más de 2MB.\nElige una más ligera.")
                    return
                self.lbl_ruta.config(text=f"Imagen: {ruta}")
        def guardar():
            m = txt.get("1.0", "end").strip()
            if not m: return
            fecha = datetime.now().strftime("%d/%m %H:%M")
            img = self.lbl_ruta.cget('text') if "Imagen:" in self.lbl_ruta.cget('text') else "Sin imagen"
            nid = query("SELECT IFNULL(MAX(id_justificante),0)+1 FROM justificante", fetch=True)[0][0]
            query("INSERT INTO justificante (id_justificante, motivo, imagen, fecha) VALUES (%s,%s,%s,%s)", (nid, f"{c_alu.get()} - {self.grupo} - {m}", img, fecha))
            self.contador["Justificante"] += 1; cargar(); txt.delete("1.0", "end"); self.lbl_ruta.config(text="Sin imagen"); self.actualizar_cards_doc()
        def eliminar():
            sel = tabla.selection()
            if sel:
                jid = tabla.item(sel[0], "values")[0]
                query("DELETE FROM justificante WHERE id_justificante=%s", (jid,))
                tabla.delete(sel[0])
        RBtn(btns, text=" Agregar Imagen", bg=C_BTN2, fg="white", font=F_BTN, width=200, height=34, radius=17, command=abrir).pack(side="left", padx=5)
        RBtn(btns, text=" Guardar", bg=C_SIDE, fg="white", font=F_BTN, width=200, height=34, radius=17, command=guardar).pack(side="left", padx=5)
        RBtn(marco, text="Eliminar Seleccionado", bg=C_BG2, fg="white", font=F_BTN, width=260, height=34, radius=17, command=eliminar).pack(pady=8)
if __name__ == "__main__":
    root = tk.Tk()
    Login(root)
    root.mainloop()
