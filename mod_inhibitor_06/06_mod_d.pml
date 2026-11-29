# Sessao do inibidor 06 modificado
# gerado por scripts/03_gerar_pml.py
# Correr a partir da pasta mod_inhibitor_06

reinitialize

# --- A. Objectos estruturais ---
load dock_06.pdb
create inhib, resn UNL
create rec, not resn UNL
delete dock_06

# --- B. Residuos envolvidos nas interaccoes ---
create int, rec and resi 39+53+54+57+61+66+149+153+168

hide everything
show sticks, inhib
show sticks, int

# --- C. Analysing the ionic interactions between the receptor and the inhibitor ---
# N6 --- Asp149-OD1
distance measure01, rec and resi 149 and name OD1, inhib and name N6
# N7 --- Asp149-OD1
distance measure02, rec and resi 149 and name OD1, inhib and name N7
group inhib_ion, measure01 measure02

# --- D. Analysing the hydrogen bonds between the receptor and the inhibitor ---
# N1 --- Glu54-OE1
distance measure03, rec and resi 54 and name OE1, inhib and name N1
# N5 --- Ser153-OG
distance measure04, rec and resi 153 and name OG, inhib and name N5
# N5 --- Lys168-O
distance measure05, rec and resi 168 and name O, inhib and name N5
# N4 --- Lys168-O
distance measure06, rec and resi 168 and name O, inhib and name N4
# O1 --- Lys39-NZ
distance measure07, rec and resi 39 and name NZ, inhib and name O1
group inhib_hb, measure03 measure04 measure05 measure06 measure07

# --- E. Analysing the weak hydrogen bonds between the receptor and the inhibitor ---
# nao detectadas

# --- F. Analysing the hydrophobic contacts between the receptor and the inhibitor ---
# F3 --- Lys53-CB
distance measure08, rec and resi 53 and name CB, inhib and name F3
# C15 --- Glu54-CB
distance measure09, rec and resi 54 and name CB, inhib and name C15
# C19 --- Glu54-CG
distance measure10, rec and resi 54 and name CG, inhib and name C19
# F1 --- Val57-CG2
distance measure11, rec and resi 57 and name CG2, inhib and name F1
# C27 --- Ile61-CD
distance measure12, rec and resi 61 and name CD, inhib and name C27
# C27 --- Leu66-CD2
distance measure13, rec and resi 66 and name CD2, inhib and name C27
group inhib_hyb, measure08 measure09 measure10 measure11 measure12 measure13

# --- Valores medidos, para conferir com a ficha ---
print("N6 --- Asp149-OD1: %.2f A" % cmd.get_distance("rec and resi 149 and name OD1", "inhib and name N6"))
print("N7 --- Asp149-OD1: %.2f A" % cmd.get_distance("rec and resi 149 and name OD1", "inhib and name N7"))
print("N1 --- Glu54-OE1: %.2f A" % cmd.get_distance("rec and resi 54 and name OE1", "inhib and name N1"))
print("N5 --- Ser153-OG: %.2f A" % cmd.get_distance("rec and resi 153 and name OG", "inhib and name N5"))
print("N5 --- Lys168-O: %.2f A" % cmd.get_distance("rec and resi 168 and name O", "inhib and name N5"))
print("N4 --- Lys168-O: %.2f A" % cmd.get_distance("rec and resi 168 and name O", "inhib and name N4"))
print("O1 --- Lys39-NZ: %.2f A" % cmd.get_distance("rec and resi 39 and name NZ", "inhib and name O1"))
print("F3 --- Lys53-CB: %.2f A" % cmd.get_distance("rec and resi 53 and name CB", "inhib and name F3"))
print("C15 --- Glu54-CB: %.2f A" % cmd.get_distance("rec and resi 54 and name CB", "inhib and name C15"))
print("C19 --- Glu54-CG: %.2f A" % cmd.get_distance("rec and resi 54 and name CG", "inhib and name C19"))
print("F1 --- Val57-CG2: %.2f A" % cmd.get_distance("rec and resi 57 and name CG2", "inhib and name F1"))
print("C27 --- Ile61-CD: %.2f A" % cmd.get_distance("rec and resi 61 and name CD", "inhib and name C27"))
print("C27 --- Leu66-CD2: %.2f A" % cmd.get_distance("rec and resi 66 and name CD2", "inhib and name C27"))

# --- Gravar ---
save 06_mod_d.pse
