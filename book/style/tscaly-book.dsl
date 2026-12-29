<!DOCTYPE style-sheet PUBLIC "-//James Clark//DTD DSSSL Style Sheet//EN" [
<!ENTITY dazy.dsl SYSTEM "../docbook/dsssl/dazy.dsl" CDATA DSSSL>
]>
<!--
    tscaly-book.dsl

    The stylesheet The tscaly Book is set with: the dazy stylesheets for
    DocBook as they lie in docbook/ (a copy; docbook/dazy.outfit says of
    what), and below what these books want otherwise. The document is a
    set of three books, and each is set to a file of its own by naming it
    for the run:

      SP_ENCODING=utf-8 dazzle -t pdf -o tscaly-user.pdf -V '(define %set-book% "book-user")' -d style/tscaly-book.dsl docbook/xml.dcl tscaly-book.xml

    (book/tools/set.sh does that for each book of the set.) Without the
    definition the set is one file, book behind book. What is said here
    for the pages of HTML too is said again in tscaly-book-html.dsl.
-->
<style-sheet>
<style-specification use="dazy">
<style-specification-body>

;; The contents name the chapters and their sections, not the sections of
;; sections: a chapter of the Developer's Guide has a section for each
;; rule under "What Must Hold".
(define %toc-section-depth% 1)

;; The front of a title page says what kind of book this is, the back
;; what it is about and under which licence it stands; both lists in the
;; order they are written here, and the title page of the set as that of
;; each of its books.
(define %titlepage-in-info-order% #f)
(define (book-titlepage-recto-elements)
  '("title" "subtitle" "releaseinfo"))
(define (book-titlepage-verso-elements)
  '("title" "abstract" "legalnotice"))
(define (set-titlepage-recto-elements) (book-titlepage-recto-elements))
(define (set-titlepage-verso-elements) (book-titlepage-verso-elements))

</style-specification-body>
</style-specification>
<external-specification id="dazy" document="dazy.dsl">
</style-sheet>
