def load_treebank(filename):
    """opens conllu file, loads data and returns a treebank data structure"""

    a_treebank = Treebank()
    a_sentence = None

    with open(filename, mode='r', encoding='utf-8') as data:
        for line in data:
            if line.startswith('# sent_id'):  # sentence identification
                a_sentence = Sentence()
                a_sentence.id = line.split('=')[1].strip()
                a_treebank.sentence_list.append(a_sentence)
            if line.startswith('# text ='):  # text identification
                #a_sentence.text = line.strip()
                a_sentence.text = line[len('# text = '):].strip()
            if not line.startswith('#') and len(line) > 1:# reads LF character too
                text = line.split('\t')
                if text[0].find('-') == -1:
                    a_sentence.word_list.append(create_worddata(line, a_treebank))
                    a_sentence.check_root()
                    #a_sentence.make_filtr()
                    a_sentence.get_strings_sent()
                    a_sentence.get_vector()
                    a_sentence.make_word_no_punct()


    a_treebank.assign_next_node()
    a_treebank.find_parent_and_children()
    a_treebank.find_all_children()
    a_treebank.check_predicate()
    a_treebank.tag_clauses()
    a_treebank.run_all_functions()
    a_treebank.amount_words_check()

    return a_treebank

def add_word_to_all_parents(word, parent):
    """adds a word to all their parents from the bottom to top of the treebank data structure"""

    if parent is not None:
        parent.all_children.append(word)
        add_word_to_all_parents(word, parent.parent)


def list_non_clausal_children(direct_children):
    """recursively creates a list of all children (==nodes) which do not belong to other clauses (==CUTS)"""

    clause_words = []

    for child in direct_children:
        if child.comment != "clause":
            clause_words.append(child)
            clause_words += list_non_clausal_children(child.direct_children)

    return clause_words


def stringify_non_clausal_children(direct_children):
    """recursively creates a string of all children which do not belong to other clauses (==CUTS)"""

    clause_words = ""

    for child in direct_children:
        if child.comment != "clause":
            clause_words += child.form + " "
            clause_words += stringify_non_clausal_children(child.direct_children)
    #print(clause_words)

    return clause_words


def process_lds(a_clausal_head):
    """identifies a segment which words are linearly and syntactically connected"""

    clausal_lds = []
    current_lds = []
    clausal_nodes = list_non_clausal_children(a_clausal_head.direct_children)

    # if a clausal head is the only clausal node
    if len(clausal_nodes) == 0:
        current_lds.append(a_clausal_head)
        clausal_lds.append(current_lds)
        return clausal_lds

    # if a clause includes more than one node
    clausal_nodes.append(a_clausal_head)  # a list of all clausal nodes including the clausal head
    clausal_nodes.sort(key=lambda word_node: word_node.id)  # sorts the list according to ID of nodes in the ascending order

    for i in range(len(clausal_nodes) - 1):

        current_node = clausal_nodes[i]

        while current_node.next_node.deprel == 'punct':
            current_node = current_node.next_node

        # if a next node == linear neighbour and child
        if current_node.next_node == clausal_nodes[i + 1] and clausal_nodes[i].id == clausal_nodes[i + 1].parentID:
            current_lds.append(clausal_nodes[i])
        # if a next node == linear neighbour and parent
        elif current_node.next_node == clausal_nodes[i + 1] and clausal_nodes[i].parentID == clausal_nodes[i + 1].id:
            current_lds.append(clausal_nodes[i])
        # none of the conditions applies -> close a segment
        else:
            current_lds.append(clausal_nodes[i])
            clausal_lds.append(current_lds)
            current_lds = []

    # processes the last node of the clause (==renegade)
    current_lds.append(clausal_nodes[-1])
    clausal_lds.append(current_lds)

    return clausal_lds


class Treebank:

    def __init__(self):
        self.sentence_list: list[Sentence()] = []
        self.pocet_plnovyzn = 0
        self.good_one = False
        self.text = ""
        self.text_lemma = ""

    def amount_words_check(self):

        pocet_vet = 0
        pocet_slov = 0

        for sentence in self.sentence_list:
            if sentence.root_good:
                pocet_vet += 1
                pocet_slov += sentence.n_word_no_punct

        if pocet_slov >= 55 and pocet_vet >= 5:
            self.good_one = True

    def assign_next_node(self):
        """adds a next node to word data"""

        for sentence in self.sentence_list:
            for i in range(len(sentence.word_list) - 1):
                sentence.word_list[i].next_node = sentence.word_list[i + 1]

                if (sentence.word_list[i].id + 1) != sentence.word_list[i + 1].id:
                    raise ValueError('ERROR!')

    def find_parent_and_children(self):  # NOTE: root parent is None!
        """interlinks the data based on the parent-child relationship"""

        for sentence in self.sentence_list:
            for word in sentence.word_list:
                if word.parentID != 0 and word.deprel != 'punct' and word.parentID is not None:
                    word.parent = sentence.word_list[word.parentID - 1]  # assign a parent in the form of a word class
                    word.parent.direct_children.append(word)  # add a child to its parent
                else:
                    sentence.root = word

                if word.deprel == 'root':
                    sentence.root_f_h = word

    def find_all_children(self):
        """finds all nodes directly and indirectly dependent on a given word in the treebank data structure"""

        for sentence in self.sentence_list:
            for word in sentence.word_list:
                if word.deprel != 'punct':
                    add_word_to_all_parents(word, word.parent)

    def run_all_functions(self):
        for sentence in self.sentence_list:
            sentence.get_h_distance()
            sentence.MDD_MHD_sentence_get()

    def check_predicate(self):
        for sentence in self.sentence_list:
            for word in sentence.word_list:
                word.check_root_predicate()
                word.check_privlastek_predicate()
                word.check_dependent_root_predicate()
                word.check_vedlejsi_predicate()
                word.check_predmetne_predicate()
                word.check_predmetne_predicate_DET()
                word.check_predmetne_predicate_SCONJ()
                word.check_predmetne_predicate_inf()
                word.check_predicate_on_predicate()
                word.check_coordinate_clause()
                word.check_coordinate_nominal_predicate()
                word.check_coordinate_SCONJ()
                word.check_coordinate_emb()
                word.check_conj_predicate()

    def tag_clauses(self):
        for sentence in self.sentence_list:
            sentence.identify_clause_words()
            for clause in sentence.clause_list:
                clause.MDD_clause_get()
                clause.get_LDS()

class Sentence:

    def __init__(self):
        self.id = None
        self.text = None
        self.root = None
        self.word_list: list[Word()] = []
        self.MDD_sentence = 0
        self.clause_list: list[Clause()] = []
        self.length_by_clause = 0
        self.num_depend_word = 0
        self.sum_of_DD = 0
        self.root_good = False
        self.MHD_sentence = 0
        self.sum_of_HD = 0
        self.num_depend_word_h = 0
        self.vector = []  # list conatains parent id of each word except punct
        self.root_f_h = None
        self.word_list_no_punct = []
        self.lemma = ""
        self.n_word_no_punct = 0
        self.pocet_plnovyzn = 0

    def identify_clause_words(self):

        for word in self.word_list:
            if word.comment == 'clause':
                clause_words_form = stringify_non_clausal_children(word.direct_children)
                clause_words_form += word.form
                clause_nodes = list_non_clausal_children(word.direct_children)
                clause_nodes.append(word)
                new_clause = Clause()
                new_clause.word_list = clause_nodes
                new_clause.clause_form = clause_words_form
                self.clause_list.append(new_clause)
                self.length_by_clause = len(self.clause_list)

            if word.deprel == 'root' and (word.upos == 'VERB' or word.upos == 'AUX') and word.xpos[0:2] != 'Vf':
                self.root_good = True

    def get_strings_sent(self):

        word_forms = []
        lemma = []
        self.pocet_plnovyzn = 0

        for word in self.word_list:
            if word.deprel != "punct":
                word_forms.append(word.form)
                lemma.append(word.lemma)
            if word.upos == "VERB" or word.upos == "ADJ" or word.upos == "NOUN" or word.upos == "ADV" or word.upos == "PROPN":
                self.pocet_plnovyzn += 1


        self.word_form = " ".join(word_forms)
        self.lemma = " ".join(lemma)

        #print(f"Sentence string made: {self.text}, {self.id}")


    def MDD_MHD_sentence_get(self):
        hodnoty = []
        hodnoty_h = []
        for word in self.word_list:
            if word.deprel != "root" and word.deprel != "punct":
                hodnoty.append(word.distance)
                hodnoty_h.append(word.h_distance)

        if len(hodnoty) != 0:
            self.MDD_sentence = sum(hodnoty) / len(hodnoty)
            self.num_depend_word = len(hodnoty)
            self.sum_of_DD = sum(hodnoty)

        if len(hodnoty_h) != 0:
            self.MHD_sentence = sum(hodnoty_h) / len(hodnoty_h)
            self.num_depend_word_h = len(hodnoty_h)
            self.sum_of_HD = sum(hodnoty_h)

    def get_h_distance(self):
        if self.root_f_h is not None:
            self.root.h_distance = 0  # Initialize the h_distance for the root word
            self.get_h_distance_recursive(self.root_f_h)
        else:
            print("No root found for the sentence.")
            print(self.text)

    def get_h_distance_recursive(self, a_word):
        for child in a_word.direct_children:
            #print(a_word.form)
            if child.upos != "PUNCT":
                child.h_distance = a_word.h_distance + 1
                self.get_h_distance_recursive(child)

    def check_root(self):

        for word in self.word_list:
            if word.deprel == 'root' and (word.upos == 'VERB' or word.upos == 'AUX') and word.xpos[0:2] != 'Vf':
                self.root_good = True

    def get_vector(self):

        vector_help = []
        for word in self.word_list:
            vector_help.append(word.parentID)

        self.vector = vector_help
        #print(self.vector)

    def make_word_no_punct(self):
        self.word_list_no_punct = []
        self.n_word_no_punct = 0

        for word in self.word_list:
            if word.upos != "PUNCT":
                self.word_list_no_punct.append(word)
                self.n_word_no_punct += 1

    def __repr__(self):
        return self.word_form

class Clause:

    def __init__(self):
        self.word_list: list[Word()] = []
        self.LDS_list: list[LDS()] = []
        self.pocet_LDS = 0
        self.MDD_clause = 0
        self.clause_form = []

    def MDD_clause_get(self):
        hodnoty = []
        for word in self.word_list:
            if word.comment != "clause" and word.deprel != "punct":
                hodnoty.append(word.distance)
        if len(hodnoty) != 0:
            self.MDD_clause = sum(hodnoty)/len(hodnoty)

    def get_LDS(self):

        for word in self.word_list:
            if word.comment == 'clause':
                lds_list = process_lds(word)
                for lds_segment in lds_list:
                    new_LDS = LDS()
                    new_LDS.delka_LDS = len(lds_segment)
                    new_LDS.word_list = lds_segment
                    new_LDS.get_strings_LDS()
                    self.LDS_list.append(new_LDS)
                    self.pocet_LDS += 1

class LDS:

    def __init__(self):
        self.word_list: list[Word()] = []
        self.delka_LDS = 0
        self.word_form = ""
        self.deprel = ""
        self.lemma = None

    def get_strings_LDS(self):

        word_forms = []
        deprels = []
        lemma = []

        for word in self.word_list:
            word_forms.append(word.form)
            deprels.append(word.deprel)
            lemma.append(word.lemma)

        self.word_form = " ".join(word_forms)
        self.deprel = " ".join(deprels)
        self.lemma = " ".join(lemma)

class Word:

    def __init__(self):
        self.id = None
        self.form = None
        self.lemma = None
        self.upos = None
        self.xpos = None
        self.feats = None
        self.parentID = None
        self.parent = None
        self.deprel = None
        self.deps = None
        self.transliteration = None
        self.comment = None
        self.next_node = None
        self.direct_children = []
        self.all_children = []
        self.distance = 0
        self.h_distance = 0

    def check_root_predicate(self):
        if self.deprel == 'root' and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
            self.comment = 'clause'

        # print('check_root_predicate_done')

    def check_privlastek_predicate(self):

        if self.parent is not None and (self.parent.upos == 'NOUN' or self.parent.upos == 'PROPN' or self.parent.upos == 'ADJ' or self.parent.upos == 'PRON'):
            if (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                self.comment = 'clause'

        # print('check_privlastek_predicate_done')

    def check_dependent_root_predicate(self):

        if self.parent is not None:
            if (self.parent.deprel == 'root' and self.parent.upos != 'SCONJ') and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                if self.deprel != 'comp:aux':
                    self.comment = 'clause'

        # print('check_dependent_root_predicate_done')

    def check_vedlejsi_predicate(self):

        if self.upos == 'SCONJ':
            for child in self.direct_children:
                if (child.upos == 'VERB' or child.upos == 'AUX') and child.xpos[0:2] != 'Vf' and child.deprel != 'comp:aux':
                    self.comment = 'clause'
                    child.comment = 'predicate_in_sconj'

        # print('check_vedlejsi_predicate_done')

    def check_predmetne_predicate(self):

        if self.parent is not None and self.parent.parent is not None:
            if ((self.parent.parent.upos == 'VERB' or self.parent.parent.upos == 'AUX') and self.parent.parent.xpos[0:2] != 'Vf' and
                    (self.parent.upos == 'VERB' or self.parent.upos == 'AUX') and self.parent.xpos[0:2] != 'Vf'):
                if self.deprel != 'comp:aux' and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                    self.comment = 'clause'

        # print('check_predmetne_predicate_done')

    def check_predmetne_predicate_DET(self):

        if self.parent is not None and self.parent.upos == 'DET':
            if self.deprel != 'comp:aux' and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                self.comment = 'clause'

        # print('check_predmetne_predicate_DET_done')

    def check_predicate_on_predicate(self):
        if self.parent is not None and (self.parent.upos == 'VERB' or self.parent.upos == 'AUX') and self.parent.xpos[0:2] != 'Vf' and self.parent.deprel != 'comp:aux':
            if self.deprel != 'comp:aux' and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                self.comment = 'clause'

        # print('check_predicate_on_predicate_done')

    def check_predmetne_predicate_SCONJ(self):

        if self.parent is not None and self.parent.parent is not None:
            if self.parent.parent.upos == 'SCONJ' and (self.parent.upos == 'VERB' or self.parent.upos == 'AUX') and self.parent.xpos[0:2] != 'Vf':
                if self.deprel != 'comp:aux' and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                    self.comment = 'clause'

        # print('check_predmetne_predicate_SCONJ_done')

    def check_predmetne_predicate_inf(self):

        if (self.upos == "VERB" or self.upos == "AUX") and self.xpos[0:2] != "Vf":
            if self.parent is not None and self.parent.upos == "VERB" and self.parent.xpos[0:2] == "Vf":
                self.comment = 'clause'

        # print('check_predmetne_predicate_inf_done')

    def check_conj_predicate(self):

        if self.deprel == 'conj' and self.parent is not None and (self.parent.upos == 'VERB' or self.parent.upos == 'AUX') and self.parent.xpos[0:2] != 'Vf':
            if (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf':
                self.comment = 'clause'

    def check_coordinate_clause(self):

        if self.parent is not None and self.parent.parent is not None:
            if ((self.parent.upos == 'CCONJ' or (self.parent.deprel == 'conj' and self.parent.upos != 'SCONJ')) and (self.parent.parent.upos == 'VERB' or self.parent.parent.upos == 'AUX')
                    and self.parent.parent.xpos[0:2] != 'Vf'):
                if (self.upos == "VERB" or self.upos == "AUX") and self.xpos[0:2] != "Vf" and self.deprel != 'comp:aux':
                    self.comment = 'clause'

        # print('check_coordinate_clause_done')

    def check_coordinate_nominal_predicate(self):
        if self.parent is not None and self.parent.parent is not None:
            if self.deprel == 'conj' and self.upos == "VERB" and self.xpos[0:2] != "Vf":
                if self.parent.upos == "ADJ" and self.parent.parent.upos == "AUX" and self.parent.parent.xpos[0:2] != "Vf":
                    self.comment = 'clause'
                elif self.parent.upos == "NOUN" and self.parent.parent.upos == "AUX" and self.parent.parent.xpos[0:2] != "Vf":
                    self.comment = 'clause'

        # print('check_coordinate_nominal_predicate_done')

    def check_coordinate_SCONJ(self):
        if self.parent is not None:
            if (self.parent.upos == 'SCONJ' and self.parent.deprel != 'root') and (self.upos == 'VERB' or self.upos == 'AUX') and self.xpos[0:2] != 'Vf' and self.deprel == 'conj':
                self.comment = 'clause'

        # print('check_coordinate_SCONJ_done')

    def check_coordinate_emb(self):

        if self.parent is not None:
            # print('Mám parenta: ' + self.form + '; ' + self.parent.form)
            if self.parent.deprel == 'conj' and (
                    self.parent.upos == "VERB" or self.parent.upos == "AUX") and self.parent.xpos[0:2] != 'Vf':
                if (self.upos == "VERB" or self.upos == "AUX") and self.xpos[0:2] != "Vf" and self.deprel == 'conj@emb':
                    self.comment = 'clause'

        # print('check_coordinate_emb')

    def __repr__(self):
        return self.form

def create_worddata(a_line, a_treebank):
    """processes data from a word line"""

    new_word = Word()
    word_data = a_line.split('\t')
    new_word.id = int(word_data[0])
    new_word.form = str(word_data[1].strip()).lower()  # strip fc for arbitrary spaces #vždy bude malými písmeny
    new_word.lemma = word_data[2]
    new_word.upos = word_data[3]
    new_word.xpos = word_data[4]
    new_word.feats = word_data[5]
    if word_data[6] != '_':
        new_word.parentID = int(word_data[6])
    else:
        new_word.parentID = None
    new_word.deprel = word_data[7]
    new_word.deps = word_data[8]
    if new_word.deprel != "root" and new_word.deprel != "punct":
        new_word.distance = abs(new_word.parentID - new_word.id)
    #if new_word.upos == "VERB" or new_word.upos == "ADJ" or new_word.upos == "NOUN" or new_word.upos == "ADV" or new_word.upos == "PROPN":
        #a_treebank.pocet_plnovyzn += 1
    #if new_word.upos != "PUNCT":
        #a_treebank.pocet_slov += 1
        #a_treebank.text += new_word.form + " "
        #a_treebank.text_lemma += new_word.lemma + " "
    if new_word.deprel != "root" and new_word.deprel != "punct" and new_word.parentID is not None:
        new_word.distance = abs(new_word.parentID - new_word.id)
    if 'Translit' in a_line:
        new_word.transliteration = word_data[9].split('=')[-1].strip().lower()  # strip fc for arbitrary spaces
    #a_treebank.amount_words_check()

    return new_word
