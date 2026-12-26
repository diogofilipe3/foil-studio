// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 diogofilipe3
import java.awt.*;
import java.awt.event.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.prefs.*;

/**
 * Comanda o JavaFoil instalado, sem janela, a partir do programa principal.
 * Lê uma instrução por linha em stdin (campos separados por TAB) e responde em stdout.
 * As preferências ficam só em memória: as do utilizador nunca são lidas nem escritas.
 */
public class FoilHost {
    public static class MemFactory implements PreferencesFactory {
        static final Preferences U = new Mem(null, ""), S = new Mem(null, "");
        public Preferences userRoot() { return U; }
        public Preferences systemRoot() { return S; }
    }

    static class Mem extends AbstractPreferences {
        final Map<String, String> m = new HashMap<String, String>();
        final Map<String, Mem> k = new HashMap<String, Mem>();
        Mem(AbstractPreferences p, String n) { super(p, n); }
        protected void putSpi(String a, String b) { m.put(a, b); }
        protected String getSpi(String a) { return m.get(a); }
        protected void removeSpi(String a) { m.remove(a); }
        protected void removeNodeSpi() { }
        protected String[] keysSpi() { return m.keySet().toArray(new String[0]); }
        protected String[] childrenNamesSpi() { return k.keySet().toArray(new String[0]); }
        protected AbstractPreferences childSpi(String n) {
            Mem c = k.get(n);
            if (c == null) k.put(n, c = new Mem(this, n));
            return c;
        }
        protected void syncSpi() { }
        protected void flushSpi() { }
    }

    static Object jf;
    static final Map<String, Object> cards = new HashMap<String, Object>();
    static final StringBuffer dialogs = new StringBuffer();
    static PrintStream out;

    static void texts(Component c, StringBuffer b) {
        if (c instanceof Label) b.append(((Label) c).getText()).append(' ');
        else if (c instanceof TextComponent) b.append(((TextComponent) c).getText()).append(' ');
        if (c instanceof Container) for (Component d : ((Container) c).getComponents()) texts(d, b);
    }

    static Object convert(Class<?> t, String s) {
        if (t == int.class) return (int) Math.round(Double.parseDouble(s));
        if (t == double.class) return Double.parseDouble(s);
        if (t == boolean.class) return s.equals("1") || s.equals("true");
        if (t == int[].class) {
            String[] p = s.split(",");
            int[] r = new int[p.length];
            for (int i = 0; i < r.length; i++) r[i] = Integer.parseInt(p[i].trim());
            return r;
        }
        if (t == String.class) return s;
        throw new IllegalArgumentException("tipo " + t);
    }

    static Object call(Object o, String name, String[] a, int from) throws Throwable {
        for (Method m : o.getClass().getMethods()) {
            Class<?>[] p = m.getParameterTypes();
            if (!m.getName().equals(name) || p.length != a.length - from) continue;
            if (name.equals("Select") && p[0] != int[].class) continue;
            Object[] v = new Object[p.length];
            for (int i = 0; i < v.length; i++) v[i] = convert(p[i], a[from + i]);
            try {
                return m.invoke(o, v);
            } catch (InvocationTargetException e) {
                throw e.getCause();
            }
        }
        throw new NoSuchMethodException(name + "/" + (a.length - from));
    }

    static void findCards() throws Exception {
        for (Field f : jf.getClass().getDeclaredFields()) {
            if (!f.getType().getName().endsWith("Card")) continue;
            f.setAccessible(true);
            Object c = f.get(jf);
            String n = f.getType().getSimpleName();
            if (c != null) cards.put(n.substring(0, n.length() - 4), c);
        }
    }

    static String clean(String s) { return s == null ? "" : s.replace('\r', ' ').replace('\n', ' ').replace('\t', ' '); }

    public static void main(String[] args) throws Exception {
        System.setProperty("java.util.prefs.PreferencesFactory", "FoilHost$MemFactory");
        out = new PrintStream(new FileOutputStream(FileDescriptor.out), true, "UTF-8");
        System.setOut(System.err);
        Toolkit.getDefaultToolkit().addAWTEventListener(new AWTEventListener() {
            public void eventDispatched(AWTEvent e) {
                if (e.getID() != WindowEvent.WINDOW_OPENED && e.getID() != ComponentEvent.COMPONENT_SHOWN) return;
                Object s = e.getSource();
                if (s instanceof Dialog) {
                    texts((Dialog) s, dialogs);
                    ((Dialog) s).dispose();
                }
            }
        }, AWTEvent.WINDOW_EVENT_MASK | AWTEvent.COMPONENT_EVENT_MASK);
        try {
            Class<?> c = Class.forName("MH.JavaFoil.JavaFoil");
            jf = c.getConstructor().newInstance();
            c.getMethod("startEmbedded", String.class).invoke(jf, args[0]);
            findCards();
            call(cards.get("Options"), "Country", new String[]{"0"}, 0);
            boolean js = false;
            try { js = new javax.script.ScriptEngineManager().getEngineByName("ECMAScript") != null; } catch (Throwable t) { }
            String v = "";
            try { v = String.valueOf(Class.forName("MH.JavaFoil.GlobalSettings").getField("sVersion").get(null)); } catch (Throwable t) { }
            out.println("READY\t" + clean(v) + "\t" + (js ? 1 : 0) + "\t" + System.getProperty("java.version"));
        } catch (Throwable t) {
            Throwable r = t instanceof InvocationTargetException ? t.getCause() : t;
            out.println("FAIL\t" + clean(String.valueOf(r)));
            System.exit(2);
        }
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        String line;
        while ((line = in.readLine()) != null) {
            String[] a = line.split("\t", -1);
            dialogs.setLength(0);
            String r;
            try {
                if (a[0].equals("quit")) break;
                else if (a[0].equals("script")) {
                    StringBuilder b = new StringBuilder();
                    Reader f = new InputStreamReader(new FileInputStream(a[1]), "UTF-8");
                    for (int ch; (ch = f.read()) >= 0; ) b.append((char) ch);
                    f.close();
                    call(jf, "runScriptLine", new String[]{b.toString()}, 0);
                    r = "OK\ttrue";
                } else {
                    Object o = a[0].equals("JavaFoil") ? jf : cards.get(a[0]);
                    if (o == null) throw new NoSuchMethodException(a[0]);
                    r = "OK\t" + clean(String.valueOf(call(o, a[1], a, 2)));
                }
            } catch (Throwable t) {
                StackTraceElement[] st = t.getStackTrace();
                r = "ERR\t" + clean(t + (st.length > 0 ? " @ " + st[0] : ""));
            }
            out.println(r + "\t" + clean(dialogs.toString()));
        }
        System.exit(0);
    }
}
