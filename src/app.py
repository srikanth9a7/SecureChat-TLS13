"""Two independent demo-user views of a TLS-protected message service.

Run server first: python -m src.server
Then run this GUI: python -m src.app

This is NOT WhatsApp and does NOT implement end-to-end encryption or real login.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from src.client import get_messages, send_message

COLORS = {
    'background': '#0E1922', 'panel': '#142734', 'panel2': '#1D3543',
    'border': '#35505A', 'light': '#E6F0EE', 'muted': '#A2BCB7',
    'green': '#39C896', 'outgoing': '#1B584D', 'incoming': '#263C49',
}


class ChatPanel(tk.Frame):
    def __init__(self, parent, name, on_send):
        super().__init__(parent, bg=COLORS['panel'], highlightbackground=COLORS['border'],
                         highlightthickness=1)
        self.name = name
        self.on_send = on_send
        top = tk.Frame(self, bg=COLORS['panel2'], padx=16, pady=13)
        top.pack(fill='x')
        tk.Label(top, text=f'{name}  /  demo account', bg=COLORS['panel2'],
                 fg=COLORS['light'], font=('Segoe UI', 15, 'bold')).pack(anchor='w')
        tk.Label(top, text='Local participant label (not authenticated)',
                 bg=COLORS['panel2'], fg=COLORS['muted'], font=('Segoe UI', 9)).pack(anchor='w')

        scroll = tk.Frame(self, bg=COLORS['panel'])
        scroll.pack(expand=True, fill='both', padx=13, pady=13)
        self.view = tk.Text(scroll, bg=COLORS['panel'], fg=COLORS['light'],
                            font=('Segoe UI', 11), wrap='word', relief='flat', borderwidth=0,
                            state='disabled', padx=10, pady=14, spacing3=12,
                            height=10, width=14)
        self.view.pack(side='left', fill='both', expand=True)
        bar = tk.Scrollbar(scroll, command=self.view.yview)
        bar.pack(side='right', fill='y')
        self.view.configure(yscrollcommand=bar.set)
        self.view.tag_configure('own', foreground='#9EEDCB', font=('Segoe UI', 10, 'bold'))
        self.view.tag_configure('other', foreground='#A6D9FF', font=('Segoe UI', 10, 'bold'))
        self.view.tag_configure('body', foreground=COLORS['light'])
        self.view.tag_configure('empty', foreground=COLORS['muted'])
        self.view.tag_configure('detail', foreground=COLORS['muted'], font=('Segoe UI', 9))
        self._current = None
        bottom = tk.Frame(self, bg=COLORS['panel'], padx=14, pady=14)
        bottom.pack(fill='x')
        self.entry = tk.Entry(bottom, relief='flat', bg='#E7F3EF', fg='#112B30',
                              font=('Segoe UI', 12), insertbackground='#112B30')
        self.entry.pack(side='left', fill='x', expand=True, ipady=9)
        self.entry.bind('<Return>', lambda _event: self.submit())
        send = tk.Button(bottom, text='Send', command=self.submit, relief='flat',
                         bg=COLORS['green'], activebackground='#20A77C',
                         fg='#092E27', font=('Segoe UI', 11, 'bold'),
                         padx=18, pady=6, cursor='hand2')
        send.pack(side='right', padx=(9, 0))

    def submit(self):
        value = self.entry.get().strip()
        if value:
            self.on_send(self.name, value)
            self.entry.delete(0, tk.END)

    def show(self, messages):
        snapshot = [(m['id'], m['sender'], m['body']) for m in messages]
        if snapshot == self._current:
            return
        self._current = snapshot
        self.view.configure(state='normal')
        self.view.delete('1.0', tk.END)
        if not snapshot:
            self.view.insert(tk.END, 'No messages yet. Send one to begin.\n', 'empty')
        for _, sender, body in snapshot:
            tag = 'own' if sender == self.name else 'other'
            label = 'You' if sender == self.name else sender
            self.view.insert(tk.END, f'{label}\n', tag)
            # Text widget inserts literal characters, never evaluates HTML or scripts.
            self.view.insert(tk.END, f'{body}\n\n', 'body')
        self.view.configure(state='disabled')
        self.view.see(tk.END)


class SecureChatApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('SecureChat Lab | Verified TLS Messaging')
        self.geometry('1120x735')
        self.minsize(890, 585)
        self.configure(bg=COLORS['background'])
        self._last_failure = None
        self._make_layout()
        self.after(400, self.refresh)

    def _make_layout(self):
        head = tk.Frame(self, bg=COLORS['background'], padx=26, pady=22)
        head.pack(fill='x')
        tk.Label(head, text='SecureChat', font=('Segoe UI', 27, 'bold'),
                 bg=COLORS['background'], fg=COLORS['light']).pack(side='left')
        tk.Label(head, text='LOCAL TLS LAB', font=('Segoe UI', 10, 'bold'),
                 bg=COLORS['background'], fg=COLORS['green'], padx=16).pack(side='left')
        self.tls_label = tk.Label(head, text='Checking encrypted connection...',
                                  font=('Segoe UI', 10), bg=COLORS['background'],
                                  fg=COLORS['muted'])
        self.tls_label.pack(side='right')
        tk.Label(self, bg=COLORS['background'], fg=COLORS['muted'],
                 text='WhatsApp-inspired educational interface  •  No account authentication or end-to-end encryption',
                 font=('Segoe UI', 10), padx=26).pack(anchor='w')
        pair = tk.Frame(self, bg=COLORS['background'], padx=23, pady=16)
        pair.pack(fill='both', expand=True)
        pair.grid_columnconfigure(0, weight=1, uniform='chats')
        pair.grid_columnconfigure(1, weight=1, uniform='chats')
        pair.grid_rowconfigure(0, weight=1)
        self.Srikanth = ChatPanel(pair, 'Srikanth', self.send)
        self.Srikanth.grid(row=0, column=0, sticky='nsew', padx=(0, 9))
        self.Kalyan = ChatPanel(pair, 'Kalyan', self.send)
        self.Kalyan.grid(row=0, column=1, sticky='nsew', padx=(9, 0))
        footer = tk.Frame(self, bg=COLORS['background'], padx=26, pady=8)
        footer.pack(fill='x')
        self.message = tk.Label(footer, text='Connect to localhost:8765 | Verify the local server certificate',
                                fg=COLORS['muted'], bg=COLORS['background'],
                                font=('Segoe UI', 10))
        self.message.pack(anchor='w')

    def send(self, sender, body):
        try:
            status, result, version = send_message(sender, body)
            if status != 201:
                messagebox.showerror('Message rejected', result.get('error', str(result)))
                return
            self.message.configure(text=f'{sender} message accepted by server over {version}.')
            self.refresh()
        except Exception as exc:
            messagebox.showerror('Verified TLS connection failed', str(exc))

    def refresh(self):
        try:
            status, result, version = get_messages()
            if status == 200:
                self.Srikanth.show(result['messages'])
                self.Kalyan.show(result['messages'])
                self.tls_label.configure(text=f'Verified certificate  |  {version}', fg=COLORS['green'])
                self._last_failure = None
        except Exception as exc:
            self.tls_label.configure(text='No verified TLS connection', fg='#FFA58D')
            if self._last_failure != str(exc):
                self.message.configure(text='Start the server in a separate terminal: py -3 -m src.server')
                self._last_failure = str(exc)
        self.after(1500, self.refresh)


if __name__ == '__main__':
    SecureChatApp().mainloop()
