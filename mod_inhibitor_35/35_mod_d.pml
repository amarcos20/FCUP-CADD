# Sessao do inibidor 35 modificado
# gerado por scripts/03_gerar_pml.py
# Correr a partir da pasta mod_inhibitor_35

reinitialize

# --- A. Objectos estruturais ---
load dock_35.pdb
create inhib, resn UNL
create rec, not resn UNL
delete dock_35

# --- B. Residuos envolvidos nas interaccoes ---
create int, rec and resi 54+57+61+67+122+127+149+153+168

hide everything
show sticks, inhib
show sticks, int

# --- C. Analysing the ionic interactions between the receptor and the inhibitor ---
# N1 --- Asp149-OD1
distance measure01, rec and resi 149 and name OD1, inhib and name N1
group inhib_ion, measure01

# --- D. Analysing the hydrogen bonds between the receptor and the inhibitor ---
# N5 --- Asp149-OD2
distance measure02, rec and resi 149 and name OD2, inhib and name N5
# N2 --- Asp149-OD2
distance measure03, rec and resi 149 and name OD2, inhib and name N2
# N7 --- Ser153-OG
distance measure04, rec and resi 153 and name OG, inhib and name N7
# O1 --- Lys168-O
distance measure05, rec and resi 168 and name O, inhib and name O1
group inhib_hb, measure02 measure03 measure04 measure05

# --- E. Analysing the weak hydrogen bonds between the receptor and the inhibitor ---
# C6 --- Glu54-OE2
distance measure06, rec and resi 54 and name OE2, inhib and name C6
# C9 --- Asp149-OD2
distance measure07, rec and resi 149 and name OD2, inhib and name C9
# C8 --- Asp149-OD2
distance measure08, rec and resi 149 and name OD2, inhib and name C8
group inhib_whb, measure06 measure07 measure08

# --- F. Analysing the hydrophobic contacts between the receptor and the inhibitor ---
# C19 --- Val57-CG1
distance measure09, rec and resi 57 and name CG1, inhib and name C19
# C24 --- Ile61-CD
distance measure10, rec and resi 61 and name CD, inhib and name C24
# C7 --- Val67-CG1
distance measure11, rec and resi 67 and name CG1, inhib and name C7
# C21 --- Leu122-CD1
distance measure12, rec and resi 122 and name CD1, inhib and name C21
# C20 --- Phe127-CB
distance measure13, rec and resi 127 and name CB, inhib and name C20
# C3 --- Asp149-CB
distance measure14, rec and resi 149 and name CB, inhib and name C3
group inhib_hyb, measure09 measure10 measure11 measure12 measure13 measure14

# --- Valores medidos, para conferir com a ficha ---
print("N1 --- Asp149-OD1: %.2f A" % cmd.get_distance("rec and resi 149 and name OD1", "inhib and name N1"))
print("N5 --- Asp149-OD2: %.2f A" % cmd.get_distance("rec and resi 149 and name OD2", "inhib and name N5"))
print("N2 --- Asp149-OD2: %.2f A" % cmd.get_distance("rec and resi 149 and name OD2", "inhib and name N2"))
print("N7 --- Ser153-OG: %.2f A" % cmd.get_distance("rec and resi 153 and name OG", "inhib and name N7"))
print("O1 --- Lys168-O: %.2f A" % cmd.get_distance("rec and resi 168 and name O", "inhib and name O1"))
print("C6 --- Glu54-OE2: %.2f A" % cmd.get_distance("rec and resi 54 and name OE2", "inhib and name C6"))
print("C9 --- Asp149-OD2: %.2f A" % cmd.get_distance("rec and resi 149 and name OD2", "inhib and name C9"))
print("C8 --- Asp149-OD2: %.2f A" % cmd.get_distance("rec and resi 149 and name OD2", "inhib and name C8"))
print("C19 --- Val57-CG1: %.2f A" % cmd.get_distance("rec and resi 57 and name CG1", "inhib and name C19"))
print("C24 --- Ile61-CD: %.2f A" % cmd.get_distance("rec and resi 61 and name CD", "inhib and name C24"))
print("C7 --- Val67-CG1: %.2f A" % cmd.get_distance("rec and resi 67 and name CG1", "inhib and name C7"))
print("C21 --- Leu122-CD1: %.2f A" % cmd.get_distance("rec and resi 122 and name CD1", "inhib and name C21"))
print("C20 --- Phe127-CB: %.2f A" % cmd.get_distance("rec and resi 127 and name CB", "inhib and name C20"))
print("C3 --- Asp149-CB: %.2f A" % cmd.get_distance("rec and resi 149 and name CB", "inhib and name C3"))

# --- Gravar ---
save 35_mod_d.pse
