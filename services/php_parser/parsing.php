<?php

require(__DIR__ . '/../vendor/autoload.php');

use PhpParser\Error;
use PhpParser\Node;
use PhpParser\Node\Stmt\ClassMethod;
use PhpParser\NodeDumper;
use PhpParser\NodeTraverser;
use PhpParser\NodeVisitorAbstract;
use PhpParser\ParserFactory;
use PhpParser\PrettyPrinter;
use PhpParser\Node\Stmt\Function_;


function readSourceCode($filepath) {
    if (!is_readable($filepath)) {
        throw new FileNotReadableException("Cannot read file: " . $filepath);
    }

    return file_get_contents($filepath);
}


function generateRandomFileName() {
    $filename = uniqid();
    $filename .= "." . "php";

    return $filename;
}


function extractFunctionName($function) {
    preg_match('/function\s+(\w+)\s*\(/', $function, $matches);
    $functionName = $matches[1];

    return $functionName;
}


function callFunctionByName($functionName, $ast, $filename, $filepath, $targetFunction) {
    if ($functionName == 'extractFunctions') {
        extractFunctionsFromCode($ast, $filename);
    }
    elseif ($functionName == 'extractFunctionCalls') {
        extractFunctionCallsFromFunction($ast);
    }
    elseif ($functionName == 'extractExternalVariables') {
        extractExternalVariablesFromFunction($filepath, $targetFunction);
    }
}


function dumpAst($ast) {
    $dumper = new NodeDumper;
    $output = $dumper->dump($ast);
    echo $output . "\n";
}


function extractFunctionsFromCode($ast, $filename)
{
    $baseDir = __DIR__ . "/../php/";
    $dir = $baseDir . $filename;

    if (file_exists($baseDir) && !file_exists($dir)) {
        mkdir($dir);
    }

    $traverser = new NodeTraverser();
    $traverser->addVisitor(new class($dir) extends NodeVisitorAbstract {
        private $dir;

        public function __construct($dir) {
            $this->dir = $dir;
        }

        public function enterNode(Node $node)
        {
            if ($node instanceof Function_) {
                // Clean out the function body
                $prettyPrinter = new PrettyPrinter\Standard();

                $code = $prettyPrinter->prettyPrint([$node]);
                $startPos = strpos($code, "function");

                if ($startPos !== false) {
                    $code = substr($code, $startPos);
                }

                $code = preg_replace('/<[^>]*>/', '', $code);

                $output = "<?php\n\n" . $code . "\n";
                $functionName = extractFunctionName($output);
                $path = $this->dir . "/" . $functionName . ".php";

                file_put_contents($path, $output);
            }

            if ($node instanceof ClassMethod) {
                $prettyPrinter = new PrettyPrinter\Standard();

                $code = $prettyPrinter->prettyPrint([$node]);
                $startPos = strpos($code, "function");

                if ($startPos !== false) {
                    $code = substr($code, $startPos);
                }

                $code = preg_replace('/<[^>]*>/', '', $code);

                $output = "<?php\n\n" . $code . "\n";
                $functionName = extractFunctionName($output);
                $path = $this->dir . "/" . $functionName . ".php";

                file_put_contents($path, $output);
            }
        }
    });

    $ast = $traverser->traverse($ast);
    echo $dir;
}


function extractFunctionCallsFromFunction($ast)
{
    $baseDir = __DIR__ . "/../php/";
    $filename = generateRandomFileName();
    $filepath = $baseDir . "/" . $filename;

    $file = fopen($filepath, 'w');

    $traverser = new NodeTraverser();
    $traverser->addVisitor(new class($file) extends NodeVisitorAbstract {
        private $file;

        public function __construct($file) {
            $this->file = $file;
        }

        public function enterNode(Node $node)
        {
            if ($node instanceof Node\Expr\MethodCall) {
                fwrite($this->file, $node->name->name . "\n");
            } elseif ($node instanceof Node\Expr\FuncCall) {
                fwrite($this->file, $node->name . "\n");
            }
        }
    });

    $ast = $traverser->traverse($ast);
    fclose($file);
    echo $filepath;
}


function extractExternalVariablesFromFunction($filePath, $targetFunction) {
    $code = file_get_contents($filePath);
    $parser = (new ParserFactory)->create(ParserFactory::PREFER_PHP7);

    try {
        $ast = $parser->parse($code);
    } catch (PhpParser\Error $e) {
        echo 'Parse Error: ', $e->getMessage();
        return;
    }

    $baseDir = __DIR__ . "/../php/";
    $filename = generateRandomFileName();
    $filepath = $baseDir . "/" . $filename;

    $file = fopen($filepath, 'w');

    $traverser = new NodeTraverser();
    $traverser->addVisitor(new class($file, $targetFunction) extends NodeVisitorAbstract {
        private $file;
        private $targetFunction;

        public function __construct($file, $targetFunction) {
            $this->file = $file;
            $this->targetFunction = $targetFunction;
        }

        public function enterNode(Node $node) {
            if (($node instanceof Node\Stmt\Function_ && $node->name->toString() === $this->targetFunction) ||
                $node instanceof Node\Expr\Closure) {
                $localVars = array_map(function ($param) {
                    return $param->var->name;
                }, $node->params);

                if (isset($node->uses)) {
                    foreach ($node->uses as $use) {
                        $localVars[] = $use->var->name;
                    }
                }

                $this->findVariablesInStmts($node->stmts, $localVars);
            } elseif ($node instanceof Node\Stmt\Include_ || $node instanceof Node\Stmt\Require_) {
                extractExternalVariablesFromFunction($node->expr->value, $this->targetFunction);
            }
        }

        private function findVariablesInStmts(array $stmts, array $localVars) {
            foreach ($stmts as $stmt) {
                if ($stmt instanceof Node\Expr\Variable && !in_array($stmt->name, $localVars)) {
                    fwrite($this->file, $stmt->name . "\n");
                } elseif ($stmt instanceof Node\Stmt\Global_) {
                    foreach ($stmt->vars as $var) {
                        if (!in_array($var->name, $localVars)) {
                            fwrite($this->file, $var->name . "\n");
                        }
                    }
                } elseif ($stmt instanceof NodeAbstract && !empty($stmt->stmts)) {
                    $this->findVariablesInStmts($stmt->stmts, $localVars);
                }
            }
        }
    });

    $traverser->traverse($ast);
    fclose($file);
    echo $filepath;
}


$filePath = "";
$functionName = "";
$fileName = "";
$code = "";
$targetFunction = "";

if ($argc > 2) {
    $filePath = str_replace("\\" , "/",$argv[1]);
    $functionName = $argv[2];

    $info = pathinfo($filePath);
    $fileName = $info['filename'];
    $code = readSourceCode($filePath);
}
elseif ($argc > 3) {
    $filePath = $argv[1];
    $functionName = $argv[2];
    $targetFunction = $argv[3];

    $fileName = basename($filePath);
    $code = readSourceCode($filePath);
}

$parser = (new ParserFactory())->create(ParserFactory::PREFER_PHP7);

try {
    $ast = $parser->parse($code);
} catch (Error $error) {
    echo "Parse error: {$error->getMessage()}";
    return;
}

callFunctionByName($functionName, $ast, $fileName, $filePath, $targetFunction);

